@echo off
chcp 65001
title Memori Server
echo ===============================
echo      Memori Server Starting
echo ===============================
echo.

echo Current directory: %CD%
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Virtual environment activation failed!
    pause
    exit /b 1
)

echo.
echo Checking Python...
python --version
echo.

echo Checking port 8000...
netstat -ano | findstr :8000 >nul
if %errorlevel% == 0 (
    echo WARNING: Port 8000 is already in use!
    echo Killing processes on port 8000...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do taskkill /F /PID %%a
    timeout /t 2 /nobreak >nul
)

echo.
echo Starting server on port 8000...
python -m backend.main
if errorlevel 1 (
    echo ERROR: Server startup failed!
    echo.
    echo Trying alternative port 8001...
    python -c "
import uvicorn
from backend.main import app
uvicorn.run(app, host='0.0.0.0', port=8001)
"
)
if errorlevel 1 (
    echo.
    echo Server failed to start on both ports.
    echo Please check:
    echo 1. Dependencies are installed
    echo 2. No syntax errors in code
    echo 3. Other processes using ports 8000/8001
    echo.
    pause
)
pause