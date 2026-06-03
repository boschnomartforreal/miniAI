# miniAI 5.0 - Chain-of-Thought Transformer

A powerful small language model with Chain-of-Thought reasoning, Google Search integration, and native math solving capabilities.

## 🚀 Quick Start

### Windows Users
Double-click `run.bat` or run in PowerShell:
```powershell
powershell -ExecutionPolicy Bypass -File run.ps1
```

### Linux/Mac Users
```bash
chmod +x run.sh
./run.sh
```

Or manually:
```bash
pip install -r requirements.txt
python main.py --desktop
```

## ✨ Features

- **Chain-of-Thought Reasoning**: Model shows its thinking process
- **Google Search Integration**: Real-time web search capability
- **Math Solving**: Native mathematical expression evaluation
- **Weather API**: Get weather information by location
- **Modern UI**: Beautiful, responsive web interface
- **CUDA Support**: GPU acceleration when available

## 📋 Requirements

- Python 3.9+
- 4GB RAM (8GB recommended for CUDA)
- GPU (optional, CPU mode supported)

## 🔧 Installation

### Option 1: Quick Start (Recommended)
Just double-click `run.bat` (Windows) or `run.ps1` (PowerShell)

### Option 2: Manual Installation
```bash
pip install -r requirements.txt
python main.py
```

## 🌐 Access

Once running, open your browser and go to:
```
http://127.0.0.1:5000
```

## 📡 API Endpoints

- `GET /` - Check if backend is online
- `POST /chat` - Send message to AI
- `GET /identify` - Get model information

Example:
```bash
curl -X POST http://127.0.0.1:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 2+2?"}'
```

## ⚙️ First Run

First launch trains the model (takes 2-5 minutes):
1. Model initializes
2. Training loop runs
3. Flask server starts
4. UI becomes interactive

Subsequent runs will be instant.

## 🎯 Example Queries

- "Who are you?"
- "Search for AI news"
- "Compute 150 times 3"
- "What is the weather in London?"
- "Solve (40 + 60) * 5"

## 🛠️ Troubleshooting

**"Python not found"**
- Install Python from https://www.python.org/
- Make sure to check "Add Python to PATH" during installation

**"Module not found"**
- Delete `venv/` folder if it exists
- Re-run `run.bat` or `run.ps1`

**"Address already in use"**
- Port 5000 is occupied
- Close other Flask apps or edit `main.py` to use different port

## 📝 License

Educational and demonstration purposes only.

## 🤝 Support

For issues, check the console output in the terminal window where the app is running.
