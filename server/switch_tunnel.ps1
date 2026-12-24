<#
.SYNOPSIS
    Chuyển đổi 1-click Active-Passive tên miền iot.mlem.food giữa 2 Cloudflare Tunnel:
      - Tunnel #1 (Primary LAN Server - 192.168.1.146:8910)
      - Tunnel #2 (Local Windows Backup Server - localhost:8910)

.EXAMPLE
    .\switch_tunnel.ps1 -Target status
    .\switch_tunnel.ps1 -Target local
    .\switch_tunnel.ps1 -Target primary
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [ValidateSet("status", "local", "primary")]
    [string]$Target = "status",

    [switch]$SkipSync,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$ServerDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $ServerDir ".venv\Scripts\python.exe"
$EnvFile   = Join-Path $ServerDir ".env"
$BackupEnv = Join-Path $ServerDir ".env.backup"

function Read-DotEnv {
    param([string]$Path)
    $map = @{}
    if (-not (Test-Path $Path)) { return $map }
    Get-Content $Path | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#") -and $line.Contains("=")) {
            $parts = $line.Split("=", 2)
            $key = $parts[0].Trim()
            $val = $parts[1].Trim().Trim('"').Trim("'")
            $map[$key] = $val
        }
    }
    return $map
}

function Get-Health {
    param([string]$BaseUrl, [int]$TimeoutSec = 4)
    if (-not $BaseUrl) { return $null }
    try {
        return Invoke-RestMethod -Uri ($BaseUrl.TrimEnd("/") + "/api/health") -TimeoutSec $TimeoutSec
    } catch {
        return $null
    }
}

function Invoke-CfApi {
    param(
        [string]$Method,
        [string]$Endpoint,
        [string]$Token,
        [object]$Body = $null
    )
    $headers = @{
        "Authorization" = "Bearer $Token"
        "Content-Type"  = "application/json"
    }
    $uri = "https://api.cloudflare.com/client/v4$Endpoint"
    if ($null -ne $Body) {
        $json = $Body | ConvertTo-Json -Depth 15 -Compress
        return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers -Body $json -TimeoutSec 15
    }
    return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers -TimeoutSec 15
}

function Ensure-TunnelIngress {
    param(
        [string]$Token,
        [string]$AccountId,
        [string]$TunnelId,
        [string]$Hostname,
        [string]$ServiceUrl
    )
    Write-Host "[..] Kiem tra & cap nhat ingress rule '$Hostname -> $ServiceUrl' tren Tunnel $TunnelId..." -ForegroundColor Cyan
    try {
        $cfgResp = Invoke-CfApi -Method "GET" -Endpoint "/accounts/$AccountId/cfd_tunnel/$TunnelId/configurations" -Token $Token
    } catch {
        Write-Host "[!] Khong doc duoc remote config cua Tunnel $TunnelId (co the la Tunnel quan ly bang config.yml cuc bo). Chi tiet: $_" -ForegroundColor Yellow
        return $false
    }

    if (-not $cfgResp.success -or -not $cfgResp.result -or -not $cfgResp.result.config) {
        Write-Host "[!] Tunnel $TunnelId chua co remote config tren Dashboard (bo qua cap nhat ingress tu xa)." -ForegroundColor Yellow
        return $false
    }

    $currentConfig = $cfgResp.result.config
    $existingIngress = @()
    if ($currentConfig.ingress) {
        $existingIngress = @($currentConfig.ingress)
    }

    # Nếu rule khớp chính xác đã tồn tại sẵn thì không cần gọi PUT (an toàn tuyệt đối cho các hostname khác)
    foreach ($rule in $existingIngress) {
        $ruleHost = $null
        if ($rule.PSObject.Properties.Name -contains "hostname") {
            $ruleHost = $rule.hostname
        }
        if ($ruleHost -eq $Hostname -and $rule.service -eq $ServiceUrl) {
            Write-Host "[OK] Ingress '$Hostname -> $ServiceUrl' da co san tren Tunnel $TunnelId (khong can ghi de)." -ForegroundColor Green
            return $true
        }
    }

    # Bao toan TOAN BO cac hostname/rule khac dang chay tren tunnel nay
    $newIngress = New-Object System.Collections.ArrayList
    $updated = $false
    $catchAll = $null

    foreach ($rule in $existingIngress) {
        $ruleHost = $null
        if ($rule.PSObject.Properties.Name -contains "hostname") {
            $ruleHost = $rule.hostname
        }

        if (-not $ruleHost) {
            $catchAll = $rule
            continue
        }

        if ($ruleHost -eq $Hostname) {
            if ($rule.service -eq $ServiceUrl) {
                $updated = $true
                [void]$newIngress.Add($rule)
            } else {
                $cloned = [ordered]@{
                    hostname = $Hostname
                    service  = $ServiceUrl
                }
                if ($rule.PSObject.Properties.Name -contains "originRequest" -and $rule.originRequest) {
                    $cloned["originRequest"] = $rule.originRequest
                }
                [void]$newIngress.Add($cloned)
                $updated = $true
            }
        } else {
            [void]$newIngress.Add($rule)
        }
    }

    if (-not $updated) {
        [void]$newIngress.Add([ordered]@{
            hostname = $Hostname
            service  = $ServiceUrl
        })
    }

    if ($null -ne $catchAll) {
        [void]$newIngress.Add($catchAll)
    } else {
        [void]$newIngress.Add([ordered]@{ service = "http_status:404" })
    }

    $payloadConfig = [ordered]@{
        ingress = @($newIngress)
    }
    if ($currentConfig.PSObject.Properties.Name -contains "warp-routing" -and $currentConfig."warp-routing") {
        $payloadConfig["warp-routing"] = $currentConfig."warp-routing"
    }

    $putResp = Invoke-CfApi -Method "PUT" `
        -Endpoint "/accounts/$AccountId/cfd_tunnel/$TunnelId/configurations" `
        -Token $Token `
        -Body @{ config = $payloadConfig }

    if (-not $putResp.success) {
        throw "Cap nhat ingress that bai tren Tunnel $TunnelId."
    }

    Write-Host "[OK] Da bao dam ingress '$Hostname -> $ServiceUrl' tren Tunnel $TunnelId (giu nguyen cac hostname khac)." -ForegroundColor Green
    return $true
}

function Set-DnsTunnelCname {
    param(
        [string]$Token,
        [string]$ZoneId,
        [string]$Hostname,
        [string]$TargetTunnelId
    )
    $targetCname = "$TargetTunnelId.cfargotunnel.com"
    Write-Host "[..] Cap nhat DNS CNAME '$Hostname -> $targetCname' (Proxied)..." -ForegroundColor Cyan

    $listResp = Invoke-CfApi -Method "GET" -Endpoint "/zones/$ZoneId/dns_records?name=$Hostname" -Token $Token
    if (-not $listResp.success) {
        throw "Khong truy van duoc DNS records cho $Hostname."
    }

    $existing = $listResp.result | Where-Object { $_.type -eq "CNAME" -and $_.name -eq $Hostname } | Select-Object -First 1
    $recordBody = @{
        type    = "CNAME"
        name    = $Hostname
        content = $targetCname
        ttl     = 1
        proxied = $true
    }

    if ($existing) {
        if ($existing.content -eq $targetCname -and $existing.proxied -eq $true) {
            Write-Host "[OK] DNS CNAME '$Hostname' da tro san vao $targetCname." -ForegroundColor Green
            return
        }
        $upd = Invoke-CfApi -Method "PUT" -Endpoint "/zones/$ZoneId/dns_records/$($existing.id)" -Token $Token -Body $recordBody
        if (-not $upd.success) {
            throw "Cap nhat DNS CNAME that bai."
        }
        Write-Host "[OK] Da cap nhat DNS CNAME '$Hostname -> $targetCname'." -ForegroundColor Green
    } else {
        $crt = Invoke-CfApi -Method "POST" -Endpoint "/zones/$ZoneId/dns_records" -Token $Token -Body $recordBody
        if (-not $crt.success) {
            throw "Tao moi DNS CNAME that bai."
        }
        Write-Host "[OK] Da tao moi DNS CNAME '$Hostname -> $targetCname'." -ForegroundColor Green
    }
}

function Wait-PublicVerify {
    param(
        [string]$PublicUrl,
        [string]$ExpectedTarget,
        [string]$LocalRole,
        [int]$MaxWaitSec = 30
    )
    Write-Host "[..] Dang xac nhan https://iot.mlem.food/api/health (toi da ${MaxWaitSec}s)..." -ForegroundColor Cyan
    $deadline = (Get-Date).AddSeconds($MaxWaitSec)
    while ((Get-Date) -lt $deadline) {
        $h = Get-Health -BaseUrl $PublicUrl -TimeoutSec 4
        if ($h -and $h.status -eq "ok") {
            $remoteRole = if ($h.PSObject.Properties.Name -contains "role") { [string]$h.role } else { "primary" }
            if ($ExpectedTarget -eq "local" -and $remoteRole -eq $LocalRole) {
                Write-Host "[OK] XAC NHAN THANH CONG: $PublicUrl dang phuc vu boi LOCAL BACKUP (role=$remoteRole, node=$($h.node_name))!" -ForegroundColor Green
                return $true
            }
            if ($ExpectedTarget -eq "primary" -and $remoteRole -ne $LocalRole) {
                Write-Host "[OK] XAC NHAN THANH CONG: $PublicUrl da quay ve PRIMARY SERVER (role=$remoteRole)!" -ForegroundColor Green
                return $true
            }
        }
        Start-Sleep -Seconds 2
    }
    Write-Host "[!] Het thoi gian cho xac nhan tu dong. Hay kiem tra lai: curl $PublicUrl/api/health" -ForegroundColor Yellow
    return $false
}

# Đọc cấu hình
$BaseCfg   = Read-DotEnv $EnvFile
$BackupCfg = Read-DotEnv $BackupEnv

$ServerPort        = if ($BaseCfg["SERVER_PORT"]) { [int]$BaseCfg["SERVER_PORT"] } else { 8910 }
$LocalUrl          = "http://127.0.0.1:$ServerPort"
$LocalRole         = if ($BackupCfg["SERVER_ROLE"]) { $BackupCfg["SERVER_ROLE"] } else { "backup-local" }
$PrimaryLanUrl     = if ($BackupCfg["PRIMARY_LAN_URL"]) { $BackupCfg["PRIMARY_LAN_URL"] } else { "http://192.168.1.146:8910" }
$Hostname          = if ($BackupCfg["CF_HOSTNAME"]) { $BackupCfg["CF_HOSTNAME"] } else { "iot.mlem.food" }
$PublicUrl         = "https://$Hostname"

$CfToken           = $BackupCfg["CF_API_TOKEN"]
$CfAccountId       = $BackupCfg["CF_ACCOUNT_ID"]
$CfZoneId          = $BackupCfg["CF_ZONE_ID"]
$CfPrimaryTunnelId = $BackupCfg["CF_PRIMARY_TUNNEL_ID"]
$CfLocalTunnelId   = $BackupCfg["CF_LOCAL_TUNNEL_ID"]
$CfLocalSvcUrl     = if ($BackupCfg["CF_LOCAL_SERVICE_URL"]) { $BackupCfg["CF_LOCAL_SERVICE_URL"] } else { "http://localhost:$ServerPort" }
$CfPrimarySvcUrl   = if ($BackupCfg["CF_PRIMARY_SERVICE_URL"]) { $BackupCfg["CF_PRIMARY_SERVICE_URL"] } else { $PrimaryLanUrl }

$HasCfApi = [bool]($CfToken -and $CfAccountId -and $CfZoneId -and $CfLocalTunnelId -and $CfPrimaryTunnelId)

# ==================== MODE: STATUS ====================
if ($Target -eq "status") {
    Write-Host "==================================================================" -ForegroundColor Cyan
    Write-Host "  TRANG THAI SMART GARDEN ACTIVE-PASSIVE ($Hostname)" -ForegroundColor Cyan
    Write-Host "==================================================================" -ForegroundColor Cyan

    $hLocal   = Get-Health -BaseUrl $LocalUrl -TimeoutSec 2
    $hPrimary = Get-Health -BaseUrl $PrimaryLanUrl -TimeoutSec 3
    $hPublic  = Get-Health -BaseUrl $PublicUrl -TimeoutSec 5

    if ($hLocal) {
        $espLocal = ($hLocal.esp32_connected -join ", ")
        Write-Host ("  [LOCAL  ] ONLINE  | {0} | role={1} | node={2} | esp32=[{3}]" -f $LocalUrl, $hLocal.role, $hLocal.node_name, $espLocal) -ForegroundColor Green
    } else {
        Write-Host ("  [LOCAL  ] OFFLINE | {0}" -f $LocalUrl) -ForegroundColor DarkYellow
    }

    if ($hPrimary) {
        $pRole = if ($hPrimary.PSObject.Properties.Name -contains "role") { $hPrimary.role } else { "primary" }
        $espPrim = ($hPrimary.esp32_connected -join ", ")
        Write-Host ("  [PRIMARY] ONLINE  | {0} | role={1} | esp32=[{2}]" -f $PrimaryLanUrl, $pRole, $espPrim) -ForegroundColor Green
    } else {
        Write-Host ("  [PRIMARY] OFFLINE / NGOAI LAN | {0}" -f $PrimaryLanUrl) -ForegroundColor DarkYellow
    }

    if ($hPublic) {
        $pubRole = if ($hPublic.PSObject.Properties.Name -contains "role") { $hPublic.role } else { "primary" }
        $pubEsp  = ($hPublic.esp32_connected -join ", ")
        $activeLabel = if ($pubRole -eq $LocalRole) { "LOCAL BACKUP" } else { "PRIMARY SERVER" }
        Write-Host ("  [PUBLIC ] ONLINE  | {0} -> DANG TRO VAO: {1} (role={2}, esp32=[{3}])" -f $PublicUrl, $activeLabel, $pubRole, $pubEsp) -ForegroundColor Cyan
    } else {
        Write-Host ("  [PUBLIC ] OFFLINE / LOI | {0}" -f $PublicUrl) -ForegroundColor Red
    }

    if ($CfToken -and $CfZoneId) {
        try {
            $dns = Invoke-CfApi -Method "GET" -Endpoint "/zones/$CfZoneId/dns_records?type=CNAME&name=$Hostname" -Token $CfToken
            $rec = $dns.result | Select-Object -First 1
            if ($rec) {
                $who = "Khac"
                if ($CfPrimaryTunnelId -and $rec.content -like "$CfPrimaryTunnelId*") { $who = "Tunnel #1 (PRIMARY)" }
                if ($CfLocalTunnelId -and $rec.content -like "$CfLocalTunnelId*") { $who = "Tunnel #2 (LOCAL BACKUP)" }
                Write-Host ("  [CF DNS ] CNAME   | {0} -> {1} ({2}, proxied={3})" -f $rec.name, $rec.content, $who, $rec.proxied) -ForegroundColor Magenta
            }
        } catch {
            Write-Host "  [CF DNS ] Khong truy van duoc Cloudflare API: $_" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  [CF API ] Chua cau hinh CF_API_TOKEN trong server\.env.backup (dang dung che do Dashboard thu cong)." -ForegroundColor DarkGray
    }
    exit 0
}

# ==================== MODE: SWITCH TO LOCAL ====================
if ($Target -eq "local") {
    $hLocal = Get-Health -BaseUrl $LocalUrl -TimeoutSec 3
    if (-not $hLocal -or $hLocal.status -ne "ok") {
        Write-Host "[ERR] Local Backup Server chua chay tren $LocalUrl! Hay chay '.\run_backup_local.ps1' truoc." -ForegroundColor Red
        exit 1
    }

    if (-not $SkipSync) {
        Write-Host "[..] Dong bo chot lan cuoi tu server chinh truoc khi chuyen tunnel..." -ForegroundColor Cyan
        & $PythonExe (Join-Path $ServerDir "sync_from_primary.py") --once --allow-offline
    }

    if ($HasCfApi) {
        Ensure-TunnelIngress -Token $CfToken -AccountId $CfAccountId -TunnelId $CfLocalTunnelId -Hostname $Hostname -ServiceUrl $CfLocalSvcUrl | Out-Null
        Set-DnsTunnelCname -Token $CfToken -ZoneId $CfZoneId -Hostname $Hostname -TargetTunnelId $CfLocalTunnelId
        Wait-PublicVerify -PublicUrl $PublicUrl -ExpectedTarget "local" -LocalRole $LocalRole -MaxWaitSec 30 | Out-Null
    } else {
        Write-Host ""
        Write-Host "=== CHE DO CHUYEN THU CONG TREN CLOUDFLARE ZERO TRUST DASHBOARD ===" -ForegroundColor Yellow
        Write-Host "  (Chua dien CF_API_TOKEN trong server\.env.backup)" -ForegroundColor DarkGray
        Write-Host "  1. Vao Cloudflare Zero Trust -> Networks -> Tunnels -> Tunnel #1 (Primary) -> Public Hostname -> Xoa '$Hostname'."
        Write-Host "  2. Vao Tunnel #2 (Local Windows) -> Public Hostname -> Add a public hostname:"
        Write-Host "       Subdomain: iot | Domain: mlem.food | Type: HTTP | URL: localhost:$ServerPort"
        Write-Host "  3. Nhan Save hostname. Script dang cho xac nhan (toi da 90 giay)..."
        Write-Host ""
        Wait-PublicVerify -PublicUrl $PublicUrl -ExpectedTarget "local" -LocalRole $LocalRole -MaxWaitSec 90 | Out-Null
    }

    Write-Host ""
    Write-Host "[LUU Y ESP32]" -ForegroundColor Yellow
    Write-Host "  - Neu server chinh da sap: ESP32 se tu dong noi lai sang Local Backup sau ~5-21 giay."
    Write-Host "  - Neu server chinh VAN DANG BAT (chuyen chu dong de demo): hay bam nut RESET (EN) tren ESP32"
    Write-Host "    (hoac tam dung 'sudo systemctl stop smart-garden' tren Ubuntu) de ESP32 nhay ngay sang Local!"
    exit 0
}

# ==================== MODE: SWITCH BACK TO PRIMARY ====================
if ($Target -eq "primary") {
    $hPrimary = Get-Health -BaseUrl $PrimaryLanUrl -TimeoutSec 3
    if (-not $hPrimary -and -not $Force) {
        Write-Host "[!] Khong ket noi duoc toi Primary LAN ($PrimaryLanUrl). Neu may nay dang o ngoai LAN nhung Primary van dang chay, hay them co -Force." -ForegroundColor Yellow
        exit 1
    }

    if ($HasCfApi) {
        Ensure-TunnelIngress -Token $CfToken -AccountId $CfAccountId -TunnelId $CfPrimaryTunnelId -Hostname $Hostname -ServiceUrl $CfPrimarySvcUrl | Out-Null
        Set-DnsTunnelCname -Token $CfToken -ZoneId $CfZoneId -Hostname $Hostname -TargetTunnelId $CfPrimaryTunnelId
        Wait-PublicVerify -PublicUrl $PublicUrl -ExpectedTarget "primary" -LocalRole $LocalRole -MaxWaitSec 30 | Out-Null
    } else {
        Write-Host ""
        Write-Host "=== CHE DO CHUYEN VE PRIMARY TREN CLOUDFLARE ZERO TRUST DASHBOARD ===" -ForegroundColor Yellow
        Write-Host "  1. Vao Tunnel #2 (Local Windows) -> Public Hostname -> Xoa '$Hostname'."
        Write-Host "  2. Vao Tunnel #1 (Primary) -> Public Hostname -> Add a public hostname:"
        Write-Host "       Subdomain: iot | Domain: mlem.food | Type: HTTP | URL: 192.168.1.146:$ServerPort"
        Write-Host "  3. Nhan Save hostname. Script dang cho xac nhan (toi da 90 giay)..."
        Write-Host ""
        Wait-PublicVerify -PublicUrl $PublicUrl -ExpectedTarget "primary" -LocalRole $LocalRole -MaxWaitSec 90 | Out-Null
    }
    exit 0
}
