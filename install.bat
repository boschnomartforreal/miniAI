@echo off
REM Quick installer for miniAI 5.0
REM Creates a Python virtual environment and installs all dependencies

echo.
echo ====================================================
echo         miniAI 5.0 - Installation Wizard
echo ====================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH
    echo Please install Python from https://www.python.org/
    echo Make sure to check "Add Python to PATH"
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing dependencies...
pip install -q --upgrade pip setuptools wheel
pip install -r requirements.txt

echo.
echo ====================================================
echo         Installation Complete!
echo ====================================================
echo.
echo Your application is ready. To start:
echo.
echo   1. Double-click "run.bat"  OR
echo   2. Run in terminal: python main.py
echo.

pause
