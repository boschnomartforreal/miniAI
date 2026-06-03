@echo off
REM miniAI 5.0 - PyInstaller Build Script
REM Creates a standalone executable

echo.
echo ====================================================
echo    miniAI 5.0 - Building Standalone Executable
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed
    pause
    exit /b 1
)

echo Installing build tools...
pip install -q pyinstaller

echo.
echo Building executable (this may take a few minutes)...
pyinstaller miniAI.spec

echo.
if exist "dist\miniAI\miniAI.exe" (
    echo [SUCCESS] Executable created: dist\miniAI\miniAI.exe
    echo.
    echo You can now:
    echo 1. Copy the 'dist\miniAI' folder to share with others
    echo 2. Or create an installer with NSIS/Inno Setup
    echo.
    echo Run with: dist\miniAI\miniAI.exe
) else (
    echo [FAILED] Build did not complete successfully
)

pause
