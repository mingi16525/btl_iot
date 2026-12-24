<#
.SYNOPSIS
    Dừng sạch các tiến trình thuộc cụm Local Backup Server do run_backup_local.ps1 khởi chạy
    (không ảnh hưởng tới Windows Service Cloudflared của hệ thống).
#>
$ErrorActionPreference = "SilentlyContinue"

$ServerDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$RuntimeDir = Join-Path $ServerDir ".backup_runtime"

function Stop-TrackedPid {
    param([string]$Name, [string]$PidFile)
    if (-not (Test-Path $PidFile)) {
        Write-Host "[i] ${Name}: khong co PID file." -ForegroundColor DarkGray
        return
    }
    $raw = (Get-Content $PidFile | Select-Object -First 1)
    $pidNum = 0
    if ($raw -and [int]::TryParse($raw.Trim(), [ref]$pidNum)) {
        $proc = Get-Process -Id $pidNum -ErrorAction SilentlyContinue
        if ($proc) {
            Stop-Process -Id $pidNum -Force -ErrorAction SilentlyContinue
            Write-Host "[OK] Da dung $Name (PID=$pidNum)." -ForegroundColor Green
        } else {
            Write-Host "[i] ${Name}: PID=$pidNum khong con chay." -ForegroundColor DarkGray
        }
    }
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
}

Write-Host "=== DUNG CUM SMART GARDEN LOCAL BACKUP ===" -ForegroundColor Cyan
Stop-TrackedPid -Name "Sync worker"          -PidFile (Join-Path $RuntimeDir "sync.pid")
Stop-TrackedPid -Name "Local FastAPI server" -PidFile (Join-Path $RuntimeDir "server.pid")
Stop-TrackedPid -Name "Local cloudflared"    -PidFile (Join-Path $RuntimeDir "cloudflared.pid")

Start-Sleep -Milliseconds 500
try {
    $h = Invoke-RestMethod -Uri "http://127.0.0.1:8910/api/health" -TimeoutSec 2
    if ($h) {
        Write-Host "[!] Cong 8910 van dang co tien trinh khac lang nghe (khong duoc khoi chay boi run_backup_local.ps1)." -ForegroundColor Yellow
    }
} catch {
    Write-Host "[OK] Cong 8910 da duoc giai phong." -ForegroundColor Green
}
