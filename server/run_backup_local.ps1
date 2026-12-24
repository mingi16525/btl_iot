<#
.SYNOPSIS
    Khởi chạy cụm Smart Garden Local Backup Server ở chế độ Standby sẵn sàng:
      1. FastAPI Server cục bộ (cổng 8910, role=backup-local)
      2. Tiến trình đồng bộ định kỳ ngưỡng AUTO & lịch sử cảm biến từ server chính
      3. Kiểm tra Windows Service Cloudflared (hoặc khởi chạy Tunnel #2 nếu được cấu hình)

.EXAMPLE
    .\run_backup_local.ps1
    .\run_backup_local.ps1 -Activate
    .\run_backup_local.ps1 -NoSync
#>
[CmdletBinding()]
param(
    [switch]$Activate,
    [switch]$NoSync,
    [switch]$NoTunnel
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$ServerDir   = Split-Path -Parent $MyInvocation.MyCommand.Path
$RuntimeDir  = Join-Path $ServerDir ".backup_runtime"
$PythonExe   = Join-Path $ServerDir ".venv\Scripts\python.exe"
$EnvFile     = Join-Path $ServerDir ".env"
$EnvExample  = Join-Path $ServerDir ".env.example"
$BackupEnv   = Join-Path $ServerDir ".env.backup"
$BackupTpl   = Join-Path $ServerDir ".env.backup.example"

New-Item -ItemType Directory -Force -Path $RuntimeDir | Out-Null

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

function Test-PidRunning {
    param([string]$PidFile)
    if (-not (Test-Path $PidFile)) { return $null }
    $raw = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    if (-not $raw) { return $null }
    $pidNum = 0
    if (-not [int]::TryParse($raw.Trim(), [ref]$pidNum)) { return $null }
    $proc = Get-Process -Id $pidNum -ErrorAction SilentlyContinue
    if ($proc) { return $proc }
    return $null
}

function Get-LocalHealth {
    param([int]$Port)
    try {
        return Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/health" -TimeoutSec 2
    } catch {
        return $null
    }
}

# 1. Đảm bảo .venv, .env, .env.backup tồn tại
if (-not (Test-Path $PythonExe)) {
    Write-Host "[!] Chua co .venv, dang tao moi va cai dat thu vien..." -ForegroundColor Yellow
    python -m venv (Join-Path $ServerDir ".venv")
    & $PythonExe -m pip install -r (Join-Path $ServerDir "requirements.txt")
}

if (-not (Test-Path $EnvFile) -and (Test-Path $EnvExample)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "[i] Da tao server\.env tu .env.example" -ForegroundColor Cyan
}

if (-not (Test-Path $BackupEnv) -and (Test-Path $BackupTpl)) {
    Copy-Item $BackupTpl $BackupEnv
    Write-Host "[i] Da tao server\.env.backup tu .env.backup.example (ban co the dien them Cloudflare API Token sau)." -ForegroundColor Cyan
}

$BaseCfg   = Read-DotEnv $EnvFile
$BackupCfg = Read-DotEnv $BackupEnv

$ServerPort = if ($BaseCfg["SERVER_PORT"]) { [int]$BaseCfg["SERVER_PORT"] } else { 8910 }
$ServerRole = if ($BackupCfg["SERVER_ROLE"]) { $BackupCfg["SERVER_ROLE"] } else { "backup-local" }
$NodeName   = if ($BackupCfg["SERVER_NODE_NAME"]) { $BackupCfg["SERVER_NODE_NAME"] } else { "windows-local-backup" }
$SyncSec    = if ($BackupCfg["SYNC_INTERVAL_SEC"]) { [int]$BackupCfg["SYNC_INTERVAL_SEC"] } else { 60 }

$env:SERVER_ROLE      = $ServerRole
$env:SERVER_NODE_NAME = $NodeName

Write-Host "==================================================================" -ForegroundColor Green
Write-Host "  SMART GARDEN LOCAL BACKUP SERVER (ACTIVE-PASSIVE STANDBY)" -ForegroundColor Green
Write-Host "  Role      : $ServerRole ($NodeName)" -ForegroundColor Yellow
Write-Host "  Local URL : http://127.0.0.1:$ServerPort" -ForegroundColor Cyan
Write-Host "  Domain    : https://iot.mlem.food" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Green

# 2. Khởi chạy FastAPI Local Server (cổng 8910)
$ServerPidFile = Join-Path $RuntimeDir "server.pid"
$ServerLogOut  = Join-Path $RuntimeDir "server.log"
$ServerLogErr  = Join-Path $RuntimeDir "server.err.log"

$health = Get-LocalHealth -Port $ServerPort
if ($health -and $health.status -eq "ok") {
    Write-Host "[OK] Local FastAPI server da dang chay tren cong $ServerPort (role=$($health.role), node=$($health.node_name))." -ForegroundColor Green
} else {
    Write-Host "[..] Dang khoi dong Local FastAPI server tren cong $ServerPort..." -ForegroundColor Cyan
    $uvicornArgs = @("-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "$ServerPort", "--proxy-headers", "--forwarded-allow-ips=*")
    $serverProc = Start-Process -FilePath $PythonExe `
        -ArgumentList $uvicornArgs `
        -WorkingDirectory $ServerDir `
        -WindowStyle Hidden `
        -RedirectStandardOutput $ServerLogOut `
        -RedirectStandardError $ServerLogErr `
        -PassThru
    Set-Content -Path $ServerPidFile -Value $serverProc.Id

    $ready = $false
    for ($i = 0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 500
        $health = Get-LocalHealth -Port $ServerPort
        if ($health -and $health.status -eq "ok") {
            $ready = $true
            break
        }
        if ($serverProc.HasExited) { break }
    }

    if (-not $ready) {
        Write-Host "[ERR] Khong khoi dong duoc Local FastAPI server! Xem log: $ServerLogErr" -ForegroundColor Red
        if (Test-Path $ServerLogErr) { Get-Content $ServerLogErr -Tail 20 }
        exit 1
    }
    Write-Host "[OK] Local FastAPI server san sang (PID=$($serverProc.Id), role=$($health.role), node=$($health.node_name))." -ForegroundColor Green
}

# 3. Đồng bộ dữ liệu từ server chính (1 lần ngay + chạy nền định kỳ)
$SyncPidFile = Join-Path $RuntimeDir "sync.pid"
$SyncLogOut  = Join-Path $RuntimeDir "sync.log"
$SyncLogErr  = Join-Path $RuntimeDir "sync.err.log"
$SyncScript  = Join-Path $ServerDir "sync_from_primary.py"

if (-not $NoSync) {
    Write-Host "[..] Dang dong bo nhanh snapshot (nguong AUTO, lich su, log) tu server chinh..." -ForegroundColor Cyan
    & $PythonExe $SyncScript --once --allow-offline

    $existingSync = Test-PidRunning -PidFile $SyncPidFile
    if ($existingSync) {
        Write-Host "[OK] Tien trinh dong bo dinh ky da dang chay (PID=$($existingSync.Id))." -ForegroundColor Green
    } else {
        $syncProc = Start-Process -FilePath $PythonExe `
            -ArgumentList @($SyncScript, "--interval", "$SyncSec") `
            -WorkingDirectory $ServerDir `
            -WindowStyle Hidden `
            -RedirectStandardOutput $SyncLogOut `
            -RedirectStandardError $SyncLogErr `
            -PassThru
        Set-Content -Path $SyncPidFile -Value $syncProc.Id
        Write-Host "[OK] Da bat dong bo dinh ky nen moi ${SyncSec}s (PID=$($syncProc.Id))." -ForegroundColor Green
    }
} else {
    Write-Host "[i] Bo qua dong bo du lieu (-NoSync)." -ForegroundColor Yellow
}

# 4. Kiểm tra / Khởi chạy Tunnel #2 (cloudflared) trên máy local
if (-not $NoTunnel) {
    $CfPidFile = Join-Path $RuntimeDir "cloudflared.pid"
    $CfLogOut  = Join-Path $RuntimeDir "cloudflared.log"
    $CfLogErr  = Join-Path $RuntimeDir "cloudflared.err.log"

    $cfServiceRunning = $false
    try {
        $svc = Get-Service -Name "*cloudflared*" -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq "Running" } | Select-Object -First 1
        if ($svc) { $cfServiceRunning = $true }
    } catch {
        # Co the khong co quyen truy cap SCM trong moi truong han che -> kiem tra bang process
    }
    $cfAnyProc = Get-Process -Name "cloudflared" -ErrorAction SilentlyContinue | Select-Object -First 1

    if ($cfServiceRunning) {
        Write-Host "[OK] Windows Service 'Cloudflared' dang chay san (khong mo trung them cloudflared.exe)." -ForegroundColor Green
    } elseif ($cfAnyProc) {
        Write-Host "[OK] Tien trinh cloudflared dang chay san (PID=$($cfAnyProc.Id))." -ForegroundColor Green
    } else {
        $cfToken = $BackupCfg["LOCAL_TUNNEL_TOKEN"]
        $cfYaml  = $BackupCfg["LOCAL_TUNNEL_CONFIG_YML"]
        $cfExe   = (Get-Command cloudflared -ErrorAction SilentlyContinue).Source

        if (-not $cfExe) {
            Write-Host "[!] Khong tim thay cloudflared.exe trong PATH." -ForegroundColor Yellow
        } elseif ($cfToken) {
            Write-Host "[..] Dang khoi dong cloudflared Tunnel #2 bang LOCAL_TUNNEL_TOKEN..." -ForegroundColor Cyan
            $cfProc = Start-Process -FilePath $cfExe `
                -ArgumentList @("tunnel", "--no-autoupdate", "run", "--token", $cfToken) `
                -WorkingDirectory $ServerDir `
                -WindowStyle Hidden `
                -RedirectStandardOutput $CfLogOut `
                -RedirectStandardError $CfLogErr `
                -PassThru
            Set-Content -Path $CfPidFile -Value $cfProc.Id
            Write-Host "[OK] Da bat cloudflared Tunnel #2 (PID=$($cfProc.Id))." -ForegroundColor Green
        } elseif ($cfYaml -and (Test-Path $cfYaml)) {
            Write-Host "[..] Dang khoi dong cloudflared Tunnel #2 bang config: $cfYaml..." -ForegroundColor Cyan
            $cfProc = Start-Process -FilePath $cfExe `
                -ArgumentList @("tunnel", "--no-autoupdate", "--config", $cfYaml, "run") `
                -WorkingDirectory $ServerDir `
                -WindowStyle Hidden `
                -RedirectStandardOutput $CfLogOut `
                -RedirectStandardError $CfLogErr `
                -PassThru
            Set-Content -Path $CfPidFile -Value $cfProc.Id
            Write-Host "[OK] Da bat cloudflared Tunnel #2 (PID=$($cfProc.Id))." -ForegroundColor Green
        } else {
            Write-Host "[!] Chua thay cloudflared dang chay va chua dien LOCAL_TUNNEL_TOKEN / LOCAL_TUNNEL_CONFIG_YML trong .env.backup." -ForegroundColor Yellow
        }
    }
}

Write-Host ""
Write-Host "Logs & PID luu tai : $RuntimeDir" -ForegroundColor DarkGray
Write-Host "Kiem tra trang thai: .\switch_tunnel.ps1 -Target status" -ForegroundColor Cyan
Write-Host "Chuyen sang LOCAL  : .\switch_tunnel.ps1 -Target local" -ForegroundColor Yellow
Write-Host "Chuyen ve PRIMARY  : .\switch_tunnel.ps1 -Target primary" -ForegroundColor Cyan
Write-Host "Dung cum backup    : .\stop_backup_local.ps1" -ForegroundColor DarkGray

if ($Activate) {
    Write-Host ""
    Write-Host "[..] Co -Activate duoc bat -> dang chuyen iot.mlem.food sang Local Backup..." -ForegroundColor Yellow
    & (Join-Path $ServerDir "switch_tunnel.ps1") -Target local -SkipSync
}
