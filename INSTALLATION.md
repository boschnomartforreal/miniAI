# miniAI 5.0 - Complete Installation Guide

## Overview

This guide covers all methods to install and run miniAI 5.0 on your system.

---

## Method 1: Quick Start (Recommended for Most Users)

### Windows
1. Open File Explorer
2. Navigate to the miniAI folder
3. **Double-click `run.bat`**
4. Wait for dependencies to install (first time only)
5. Open browser to `http://127.0.0.1:5000`

### macOS/Linux
```bash
chmod +x run.sh
./run.sh
```

---

## Method 2: Manual Installation

### Windows (Command Prompt or PowerShell)
```bash
pip install -r requirements.txt
python main.py
```

### macOS/Linux
```bash
pip3 install -r requirements.txt
python3 main.py
```

Then open: `http://127.0.0.1:5000`

---

## Method 3: Virtual Environment Installation

### Windows
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

### macOS/Linux
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
python3 main.py
```

---

## Method 4: One-Command Installation (Windows Only)

Run the installer:
```bash
install.bat
```

This automatically creates and configures a virtual environment.

---

## Method 5: PowerShell on Windows

```powershell
powershell -ExecutionPolicy Bypass -File run.ps1
```

---

## Method 6: Standalone Executable (Windows)

### Create Executable
```bash
build_exe.bat
```

### Run Executable
```bash
dist\miniAI\miniAI.exe
```

This creates a folder that can be shared without requiring Python installation.

---

## First Launch

**First Run**: The application trains the model (takes 2-5 minutes)
- Shows: "Training..." progress messages
- After training, model is cached for instant future launches

**Subsequent Runs**: Instant startup (~2-3 seconds)

---

## Requirements

- **Python**: 3.9 or higher
- **RAM**: 4GB minimum (8GB for GPU)
- **Disk**: 2GB free space
- **GPU**: Optional (NVIDIA CUDA recommended for speed)

---

## Troubleshooting

### "Python command not found"
**Solution**: Install Python from https://www.python.org/
- Windows: Check "Add Python to PATH" during installation

### "Module not found" error
**Solution**: 
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### "Port 5000 already in use"
**Solution**: 
- Close other Flask apps
- Or edit `main.py` line to change port:
  ```python
  app.run(host="127.0.0.1", port=5001, debug=False)  # Changed to 5001
  ```

### Model takes too long to load
**Solution**: 
- This is normal on first run
- GPU acceleration helps: Install CUDA and CuDNN
- Delete `trained_model.pth` to force retraining with CUDA

### Can't access from another computer
**Solution**: 
- Edit `main.py` and change:
  ```python
  app.run(host="0.0.0.0", port=5000)  # Allow external access
  ```
- Then access via: `http://[YOUR_IP]:5000`

---

## File Structure

```
miniAI/
├── main.py              # Core application (Flask + AI Model)
├── index.html           # Frontend UI
├── requirements.txt     # Python dependencies
├── setup.py             # Package configuration
├── run.bat              # Windows launcher (RECOMMENDED)
├── run.ps1              # PowerShell launcher
├── run.sh               # Linux/Mac launcher
├── install.bat          # Virtual environment installer
├── build_exe.bat        # Create standalone executable
├── build_exe.sh         # Create standalone executable (Linux/Mac)
├── miniAI.spec          # PyInstaller configuration
├── test_search.py       # Search functionality test
├── README.md            # Quick start guide
├── INSTALLATION.md      # This file
└── trained_model.pth    # Cached model (generated after first run)
```

---

## Performance Tips

1. **GPU Acceleration**: Install CUDA for 10-100x speedup
2. **First Run Optimization**: Let it train completely (don't interrupt)
3. **Memory**: Close other applications during use
4. **Network**: Use local network for best response times

---

## Uninstallation

### Windows (with virtual environment)
```bash
rmdir /s venv
del trained_model.pth
```

### macOS/Linux
```bash
rm -rf venv
rm trained_model.pth
```

---

## Advanced: Development Mode

To modify and test the code:

```bash
# Create virtual environment
python -m venv venv

# Activate
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install in development mode
pip install -e .

# Run with debug mode
python -c "
import main
import os
os.environ['FLASK_ENV'] = 'development'
main.app.run(debug=True)
"
```

---

## Support

For detailed troubleshooting:
1. Check terminal output for error messages
2. Ensure Python 3.9+ is installed
3. Run `pip install --upgrade -r requirements.txt`
4. Delete `trained_model.pth` and restart for fresh training

---

## Next Steps

After installation:
1. ✅ Try the quick chat examples
2. ✅ Test search functionality
3. ✅ Try math calculations
4. ✅ Check weather queries
