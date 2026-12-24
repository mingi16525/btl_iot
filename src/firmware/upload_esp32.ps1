<#
  Script 1-click biên dịch, nạp code lên ESP32 NodeMCU-32S và mở Serial Monitor (115200 bps).
  Cách dùng:
    - Tự động dò cổng COM và nạp:
        powershell -ExecutionPolicy Bypass -File "d:\2026.1\IoT\BTL\BTL_IoT\firmware\upload_esp32.ps1"
    - Chỉ định rõ cổng COM (VD COM3):
        powershell -ExecutionPolicy Bypass -File "d:\2026.1\IoT\BTL\BTL_IoT\firmware\upload_esp32.ps1" -Port COM3
    - Chỉ biên dịch kiểm tra (không cần cắm ESP32):
        powershell -ExecutionPolicy Bypass -File "d:\2026.1\IoT\BTL\BTL_IoT\firmware\upload_esp32.ps1" -CompileOnly
#>
param(
    [string]$Port = "",
    [switch]$CompileOnly
)

$ErrorActionPreference = "Stop"
$FwDir     = Split-Path -Parent $MyInvocation.MyCommand.Path
$SrcIno    = Join-Path $FwDir "smart_garden_esp32.ino"
$SketchDir = Join-Path $FwDir "smart_garden_esp32"
$DstIno    = Join-Path $SketchDir "smart_garden_esp32.ino"
$FQBN      = "esp32:esp32:esp32:PartitionScheme=huge_app"

$cli = (Get-Command arduino-cli -ErrorAction SilentlyContinue).Source
if (-not $cli) { $cli = "C:\Program Files\Arduino CLI\arduino-cli.exe" }
if (-not (Test-Path $cli)) {
    Write-Host "[LOI] Khong tim thay arduino-cli!" -ForegroundColor Red
    exit 1
}

# Đồng bộ file .ino chính vào thư mục sketch cùng tên
New-Item -ItemType Directory -Force -Path $SketchDir | Out-Null
Copy-Item $SrcIno $DstIno -Force

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  BIEN DICH FIRMWARE SMART GARDEN ($FQBN)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
& $cli compile --fqbn $FQBN $SketchDir
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($CompileOnly) {
    Write-Host "[OK] Bien dich thanh cong! (Che do -CompileOnly)" -ForegroundColor Green
    exit 0
}

# Tự dò cổng COM nếu người dùng chưa truyền -Port
if (-not $Port) {
    $ports = Get-CimInstance Win32_PnPEntity | Where-Object { $_.Name -match '\(COM(\d+)\)' }
    if (-not $ports) {
        Write-Host "[!] Chua phat hien cong COM nao! Hay cam cap USB (co truyen du lieu) vao ESP32." -ForegroundColor Yellow
        Write-Host "    Neu cam vao khong nhan cong COM, hay cai driver CP210x hoac CH340." -ForegroundColor Yellow
        exit 1
    }
    $first = ($ports | Select-Object -First 1).Name
    if ($first -match '\((COM\d+)\)') {
        $Port = $Matches[1]
        Write-Host "[INFO] Tu dong phat hien cong: $Port ($first)" -ForegroundColor Green
    }
}

Write-Host "==========================================================" -ForegroundColor Green
Write-Host "  DANG NAP CODE LEN ESP32 TAI CONG $Port ..." -ForegroundColor Green
Write-Host "  (Neu dung cho 'Connecting...', giu nut BOOT tren ESP32 2 giay)" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Green
& $cli upload -p $Port --fqbn $FQBN $SketchDir

Write-Host "[OK] Nap thanh cong! Dang mo Serial Monitor (115200 bps) - nhan Ctrl+C de thoat..." -ForegroundColor Cyan
& $cli monitor -p $Port -c baudrate=115200
