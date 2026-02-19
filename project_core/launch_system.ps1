$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $PSScriptRoot

Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host "   SECRETARIAT.AI: UNIFIED SYSTEM ACTIVATION" -ForegroundColor Cyan
Write-Host "=========================================================" -ForegroundColor Cyan

# Start Bridge Server in a new window
Write-Host "[1/3] Launching Database Bridge Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\database\bridge'; node server.js"

# Start Intelligence Hub API (Python) in a new window
Write-Host "[2/3] Launching Intelligence Hub API (AI Core)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\database\engine'; python bridge_ai_api.py"

# Start Frontend in a new window
Write-Host "[3/3] Launching Strategic Dashboard..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\frontend'; npm run dev"

Write-Host ""
Write-Host "✅ System orchestration complete." -ForegroundColor Green
Write-Host "Keep this window open to monitor system status." -ForegroundColor Gray
Write-Host "=========================================================" -ForegroundColor Cyan
