# miniAI 5.0 - Quick Reference

## 🎯 For End Users

### Run the App (Choose One):

**Windows - Easiest:**
```
Double-click: run.bat
```

**Windows - PowerShell:**
```powershell
powershell -ExecutionPolicy Bypass -File run.ps1
```

**Linux/Mac:**
```bash
chmod +x run.sh && ./run.sh
```

**Manual (Any OS):**
```bash
pip install -r requirements.txt
python main.py
```

### Then:
1. ⏳ First run: Wait 2-5 minutes (model training)
2. 🌐 Open browser: `http://127.0.0.1:5000`
3. 💬 Start chatting!

---

## 📊 What Happens

| Step | Time | Status |
|------|------|--------|
| Dependencies install | 1-2 min | First run only |
| Model trains | 2-5 min | First run only |
| Model loads | 2-3 sec | Every run after |
| App ready | — | Go to browser |

---

## 🎮 Try These Queries

- "Who are you?"
- "Search for AI news"
- "What is 2 + 2?"
- "Weather in London"
- "(100 + 50) * 2 = ?"

---

## 🛑 If It Doesn't Work

### **"Python not found"**
- Install: https://www.python.org/
- Must check "Add Python to PATH" ✓

### **"Module not found"**
```bash
pip install -r requirements.txt
```

### **"Port 5000 in use"**
- Close other apps using port 5000
- Or edit `main.py` line 471 to use different port

### **"Training takes too long"**
- Normal on first run (2-5 min)
- Next runs are instant
- GPU helps: Install CUDA from nvidia.com

### **"Can't connect to 127.0.0.1:5000"**
- Wait for "API starting" message
- Check console for errors
- Try: http://localhost:5000 instead

---

## 📁 File Guide

| File | Purpose |
|------|---------|
| `run.bat` | **USE THIS** (Windows) |
| `run.ps1` | Alternative Windows launcher |
| `run.sh` | Linux/Mac launcher |
| `main.py` | Backend AI + Flask server |
| `index.html` | Frontend UI |
| `requirements.txt` | Dependencies |
| `README.md` | Quick start |
| `INSTALLATION.md` | Detailed setup |
| `CHANGES.md` | What was improved |

---

## 🚀 Advanced: Create Executable

Windows:
```bash
build_exe.bat
# Shared .exe works without Python!
```

Linux/Mac:
```bash
chmod +x build_exe.sh && ./build_exe.sh
```

---

## 💡 Pro Tips

1. **Speed Up**: Delete `trained_model.pth` to retrain with GPU
2. **Change Port**: Edit line 471 in `main.py`
3. **Network Access**: Change `127.0.0.1` to `0.0.0.0` in `main.py`
4. **Virtual Env**: Run `install.bat` for isolated setup

---

## ✅ Verification Checklist

Before sharing:
- [ ] Ran successfully once (model trained)
- [ ] Can access at `http://127.0.0.1:5000`
- [ ] Chat works ("Who are you?")
- [ ] Search works ("Search for news")
- [ ] Math works ("2+2=?")

---

## 📞 Support Files

- **README.md** - Overview & features
- **INSTALLATION.md** - Full installation guide
- **CHANGES.md** - Technical improvements
- **LICENSE** - Usage rights

---

## 🎯 One-Line Commands

**Install & Run** (All at once):
```bash
pip install -r requirements.txt && python main.py
```

**Test Search Feature:**
```bash
python test_search.py
```

**Check Python Version:**
```bash
python --version
```

**Clean Cache:**
```bash
del trained_model.pth  # Windows
rm trained_model.pth   # Linux/Mac
```

---

**That's it! Your application is ready to deploy! 🎉**
