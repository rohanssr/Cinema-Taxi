# Cinema Taxi PowerShell Launcher
Write-Host "========================================================" -ForegroundColor Yellow
Write-Host "  🚕 Starting Cinema Taxi Full-Stack Application...     " -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Yellow

# 1. Start Backend in a new window
Write-Host "`n[1/2] Starting FastAPI Backend on http://localhost:8000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location 'e:\cinema-texi\backend'; .\venv\Scripts\Activate.ps1; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

Start-Sleep -Seconds 3

# 2. Start Frontend in a new window
Write-Host "[2/2] Starting Next.js Frontend on http://localhost:3000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location 'e:\cinema-texi\frontend'; npm run dev"

Write-Host "`n========================================================" -ForegroundColor Green
Write-Host "  🎉 Cinema Taxi is launching!                          " -ForegroundColor Green
Write-Host "  - Web App:  http://localhost:3000                     " -ForegroundColor White
Write-Host "  - API Docs: http://localhost:8000/docs                " -ForegroundColor White
Write-Host "========================================================`n" -ForegroundColor Green
