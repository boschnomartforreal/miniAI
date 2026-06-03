@echo off
REM miniAI 5.0 - Windows Launcher
REM This script installs dependencies and starts the application

echo.
echo ====================================================
echo         miniAI 5.0 - Starting Application
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Checking Python version...
python --version

echo.
echo [2/3] Installing dependencies...
pip install -q --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [3/3] Starting miniAI 5.0...
echo.
echo Starting Flask server on http://127.0.0.1:5000
echo Open your browser and navigate to http://127.0.0.1:5000
echo.
echo Press CTRL+C to stop the server
echo.

python main.py

pause
