#!/bin/bash

# miniAI 5.0 - Linux/Mac Launcher
# Make executable: chmod +x run.sh

echo ""
echo "====================================================="
echo "         miniAI 5.0 - Starting Application"
echo "====================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Install with: brew install python3 (macOS) or apt install python3 (Linux)"
    exit 1
fi

echo "[1/3] Checking Python version..."
python3 --version

echo ""
echo "[2/3] Installing dependencies..."
python3 -m pip install --quiet --upgrade pip
python3 -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "[3/3] Starting miniAI 5.0..."
echo ""
echo "Starting Flask server on http://127.0.0.1:5000"
echo "Open your browser and navigate to http://127.0.0.1:5000"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

python3 main.py
