# Khởi chạy Smart Garden Server trên cổng riêng 8910
$ServerDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $ServerDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Host "[!] Chua co .venv, dang tao moi va cai dat thu vien..." -ForegroundColor Yellow
    python -m venv (Join-Path $ServerDir ".venv")
    & $PythonExe -m pip install -r (Join-Path $ServerDir "requirements.txt")
}

# Đọc SERVER_ROLE / SERVER_NODE_NAME từ .env.backup (nếu có) để nhận diện node backup
$BackupEnvFile = Join-Path $ServerDir ".env.backup"
if (Test-Path $BackupEnvFile) {
    Get-Content $BackupEnvFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith("#") -and $line.Contains("=")) {
            $parts = $line.Split("=", 2)
            $k = $parts[0].Trim()
            $v = $parts[1].Trim().Trim('"').Trim("'")
            if ($k -in @("SERVER_ROLE", "SERVER_NODE_NAME") -and $v -and -not [Environment]::GetEnvironmentVariable($k)) {
                [Environment]::SetEnvironmentVariable($k, $v, "Process")
            }
        }
    }
}

$RoleLabel = if ($env:SERVER_ROLE) { $env:SERVER_ROLE } else { "primary" }
$NodeLabel = if ($env:SERVER_NODE_NAME) { $env:SERVER_NODE_NAME } else { $env:COMPUTERNAME }

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  SMART GARDEN IOT SERVER - PORT 8910 (iot.mlem.food)" -ForegroundColor Green
Write-Host "  Role      : $RoleLabel ($NodeLabel)" -ForegroundColor Yellow
Write-Host "  Local URL : http://localhost:8910" -ForegroundColor Cyan
Write-Host "  Public URL: https://iot.mlem.food" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Green

Set-Location $ServerDir
& $PythonExe -m uvicorn main:app --host 0.0.0.0 --port 8910 --proxy-headers --forwarded-allow-ips="*"
