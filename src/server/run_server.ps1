# Khởi chạy Smart Garden Server trên cổng riêng 8910
$ServerDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $ServerDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Host "[!] Chua co .venv, dang tao moi va cai dat thu vien..." -ForegroundColor Yellow
    python -m venv (Join-Path $ServerDir ".venv")
    & $PythonExe -m pip install -r (Join-Path $ServerDir "requirements.txt")
}

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  SMART GARDEN IOT SERVER - PORT 8910 (iot.mlem.food)" -ForegroundColor Green
Write-Host "  Local URL : http://localhost:8910" -ForegroundColor Cyan
Write-Host "  Public URL: https://iot.mlem.food" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Green

Set-Location $ServerDir
& $PythonExe -m uvicorn main:app --host 0.0.0.0 --port 8910
