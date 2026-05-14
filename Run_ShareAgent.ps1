# ShareAgent Quick Runner
param(
    [string]$Action = "predict",
    [string]$Ticker = "AAPL",
    [string]$Period = "7d"
)

$pythonPath = "c:\Users\jaipr\AppData\Local\Programs\Python\Python312\python.exe"
$scriptPath = Join-Path $PSScriptRoot "main.py"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "    ShareAgent - Intraday Prediction" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if ($Action -eq "train") {
    Write-Host "Training model for $Ticker (this may take a minute)..." -ForegroundColor Yellow
    Write-Host ""
    & $pythonPath $scriptPath --ticker $Ticker --train --period $Period
} elseif ($Action -eq "predict") {
    Write-Host "Getting prediction for $Ticker..." -ForegroundColor Yellow
    Write-Host ""
    & $pythonPath $scriptPath --ticker $Ticker --predict --period $Period
}

Write-Host ""
Write-Host "Done! Press Enter to exit..." -ForegroundColor Green
Read-Host