@echo off
title Cinema Taxi Launcher
echo ========================================================
echo   🚕 Starting Cinema Taxi Full-Stack Application...
echo ========================================================
echo.

echo [1/2] Starting FastAPI Backend on http://localhost:8000 ...
start "Cinema Taxi - Backend (FastAPI)" cmd /k "cd /d e:\cinema-texi\backend && call venv\Scripts\activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Next.js Frontend on http://localhost:3000 ...
start "Cinema Taxi - Frontend (Next.js)" cmd /k "cd /d e:\cinema-texi\frontend && npm run dev"

echo.
echo ========================================================
echo   🎉 Cinema Taxi is launching!
echo   - Web App:  http://localhost:3000
echo   - API Docs: http://localhost:8000/docs
echo ========================================================
echo.
echo You can keep these terminal windows open while testing.
pause
