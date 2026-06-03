#!/bin/bash

# miniAI 5.0 - PyInstaller Build Script for macOS/Linux
# Creates a standalone executable

echo ""
echo "====================================================="
echo "    miniAI 5.0 - Building Standalone Executable"
echo "====================================================="
echo ""

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "Installing build tools..."
python3 -m pip install --quiet pyinstaller

echo ""
echo "Building executable (this may take a few minutes)..."
pyinstaller miniAI.spec

echo ""
if [ -f "dist/miniAI/miniAI" ] || [ -f "dist/miniAI/miniAI.bin" ]; then
    echo "[SUCCESS] Executable created"
    echo ""
    echo "You can now:"
    echo "1. Copy the 'dist/miniAI' folder to share with others"
    echo "2. Run with: ./dist/miniAI/miniAI"
else
    echo "[FAILED] Build did not complete successfully"
fi
