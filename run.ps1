# miniAI 5.0 - PowerShell Launcher for Windows
# Run with: powershell -ExecutionPolicy Bypass -File run.ps1

Write-Host ""
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "         miniAI 5.0 - Starting Application" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[1/3] Checking Python version..." -ForegroundColor Yellow
    Write-Host $pythonVersion
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python from https://www.python.org/" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[2/3] Installing dependencies..." -ForegroundColor Yellow
python -m pip install -q --upgrade pip
python -m pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[3/3] Starting miniAI 5.0..." -ForegroundColor Green
Write-Host ""
Write-Host "Starting Flask server on http://127.0.0.1:5000" -ForegroundColor Green
Write-Host "Open your browser and navigate to http://127.0.0.1:5000" -ForegroundColor Green
Write-Host ""
Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python main.py

Read-Host "Press Enter to exit"
