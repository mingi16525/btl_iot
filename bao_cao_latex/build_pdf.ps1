# Bien dich main.tex -> main.pdf bang latexmk trong WSL (hoac pdflatex local neu co)
$ErrorActionPreference = "Stop"

$scriptDir = $PSScriptRoot
$drive = $scriptDir.Substring(0, 1).ToLower()
$rest = ($scriptDir.Substring(2)) -replace '\\', '/'
$wslPath = "/mnt/$drive$rest"

if (Get-Command wsl -ErrorAction SilentlyContinue) {
    Write-Host "Dang bien dich LaTeX qua WSL ($wslPath)..." -ForegroundColor Cyan
    wsl -- bash -c "cd '$wslPath' && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex && rm -f main.aux main.log main.out main.toc main.lof main.lot main.fls main.fdb_latexmk"
    if ($LASTEXITCODE -ne 0) {
        throw "Bien dich LaTeX trong WSL that bai (exit code $LASTEXITCODE)."
    }
} elseif (Get-Command pdflatex -ErrorAction SilentlyContinue) {
    Write-Host "Dang bien dich LaTeX bang pdflatex local..." -ForegroundColor Cyan
    Push-Location $scriptDir
    try {
        pdflatex -interaction=nonstopmode -halt-on-error main.tex
        pdflatex -interaction=nonstopmode -halt-on-error main.tex
        Remove-Item -Force -ErrorAction SilentlyContinue main.aux, main.log, main.out, main.toc, main.lof, main.lot
    } finally {
        Pop-Location
    }
} else {
    throw "Khong tim thay WSL (latexmk) hoac pdflatex. Vui long upload thu muc bao_cao_latex len Overleaf de bien dich."
}

Write-Host "Da bien dich thanh cong: $scriptDir\main.pdf" -ForegroundColor Green
