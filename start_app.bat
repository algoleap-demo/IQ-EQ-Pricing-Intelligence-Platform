@echo off
title IQ-EQ Pricing Intelligence Platform - Startup

echo ==========================================
echo Starting IQ-EQ Pricing Engine (Backend + Frontend)
echo ==========================================

cd /d "%~dp0"

REM Create virtual environment if it does not exist
if not exist ".venv" (
    echo [INFO] Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install dependencies
echo [INFO] Installing requirements...
pip install -r requirements.txt

REM Start the browser to point to the frontend
echo [INFO] Opening dashboard in your default browser...
start http://127.0.0.1:8011/

REM Start the application (serves both backend and static frontend)
echo [INFO] Starting Server...
echo Press Ctrl+C to stop the server at any time.
echo ==========================================

python app/main.py

pause
