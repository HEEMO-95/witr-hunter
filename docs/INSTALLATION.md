# 🛠️ WITR Hunter - Detailed Installation Guide

Complete step-by-step installation instructions for WITR Hunter.

---

## 📋 Prerequisites

### 1. Operating System
- **Windows 10** or **Windows 11** (64-bit)
- Administrator privileges for PowerShell cmdlets

### 2. Python
- **Python 3.8 or higher** required
- Check your version:
  ```bash
  python --version
  ```
- Download Python: [python.org/downloads](https://www.python.org/downloads/)
- **Important**: During installation, check "Add Python to PATH"

### 3. WITR CLI Tool
WITR Hunter requires the [witr](https://github.com/joshfinley/witr) command-line tool.

**Installation:**
1. Download from [witr releases](https://github.com/joshfinley/witr/releases)
2. Extract to a folder (e.g., `C:\Tools\witr`)
3. Add to PATH:
   - Press `Win + X`, select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", select "Path", click "Edit"
   - Click "New", add your witr folder path
   - Click "OK" to save

**Verify installation:**
```bash
witr --version
```

### 4. Anthropic API Key
- Sign up at [console.anthropic.com](https://console.anthropic.com/)
- Navigate to API Keys section
- Create new API key
- Save it securely (you'll need it later)

---

## 🚀 Installation Steps

### Step 1: Clone the Repository
```bash
# Using Git
git clone https://github.com/yourusername/witr-hunter.git
cd witr-hunter

# OR download ZIP from GitHub and extract
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows CMD)
venv\Scripts\activate.bat

# Activate it (Windows PowerShell)
venv\Scripts\Activate.ps1

# Activate it (Git Bash)
source venv/Scripts/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Expected output:**
```
Collecting anthropic>=0.40.0
...
Successfully installed anthropic-0.40.0 ...
```

### Step 4: Configure API Key

**Option A: Environment Variable (Recommended)**
```bash
# Windows CMD (temporary)
set ANTHROPIC_API_KEY=your_api_key_here

# Windows PowerShell (temporary)
$env:ANTHROPIC_API_KEY="your_api_key_here"

# Permanent (add to System Environment Variables)
# See "Setting Permanent Environment Variable" below
```

**Option B: .env File**
```bash
# Copy example file
copy .env.example .env

# Edit .env file and add your API key
notepad .env
```

### Step 5: Verify Installation
```bash
# Run quick scan (low cost)
python witr_hunter_v2_2.py --mode quick
```

**Success indicators:**
- No Python errors
- WITR Hunter starts
- Initial scan completes
- Report generated

---

## 🔧 Setting Permanent Environment Variable

### Windows 10/11 GUI Method:
1. Press `Win + X`, select "System"
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Under "User variables", click "New"
5. Variable name: `ANTHROPIC_API_KEY`
6. Variable value: Your API key
7. Click "OK" to save
8. **Restart terminal** for changes to take effect

### PowerShell Method:
```powershell
# Run as Administrator
[System.Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', 'your_key_here', 'User')
```

### Verify:
```bash
# CMD
echo %ANTHROPIC_API_KEY%

# PowerShell
echo $env:ANTHROPIC_API_KEY
```

---

## 🎯 Post-Installation

### First Run
```bash
# Run first scan (builds Knowledge Base)
python witr_hunter_v2_2.py

# This will:
# - Create ~/.witr/knowledge.json
# - Scan your system
# - Learn baseline processes
# - Generate report
```

### View Results
```bash
# Reports saved to current directory
# Format: witr_hunter_v2_1_report_YYYYMMDD_HHMMSS.json

# View in any text editor or JSON viewer
notepad witr_hunter_v2_1_report_20260207_044701.json
```

### Check Knowledge Base
```bash
python knowledge_base.py summary
```

---

## 🐛 Troubleshooting

### Issue: "Python not recognized"
**Solution:**
- Reinstall Python with "Add to PATH" checked
- OR manually add Python to PATH

### Issue: "witr not recognized"
**Solution:**
- Verify witr.exe is in your PATH
- Try running with full path: `C:\Tools\witr\witr.exe --version`

### Issue: "Permission denied" running PowerShell cmdlets
**Solution:**
- Run terminal as Administrator
- OR adjust PowerShell execution policy:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### Issue: "API key not found"
**Solution:**
- Verify environment variable is set: `echo %ANTHROPIC_API_KEY%`
- Restart terminal after setting environment variable
- Check .env file exists and has correct format

### Issue: "Module not found: anthropic"
**Solution:**
- Activate virtual environment: `venv\Scripts\activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### Issue: Unicode encoding errors (emojis in output)
**Solution:**
- Already handled in code (emojis avoided in Python print statements)
- If you still see issues, run with: `chcp 65001` before running

### Issue: High API costs
**Solution:**
- Use `--mode quick` for cheaper scans
- After KB builds (3-5 runs), use `--kb-skip` flag
- Set budget limit: `--budget 0.50`

---

## 📚 Next Steps

### 1. Learn the Basics
- Read [README.md](../README.md)
- Review [KB_SKIP_MODE.md](KB_SKIP_MODE.md)
- Check [CHANGELOG.md](../CHANGELOG.md)

### 2. Run Regular Scans
```bash
# Weekly routine scan (cost-effective)
python witr_hunter_v2_2.py --kb-skip --mode quick
```

### 3. Explore Features
```bash
# Different modes
python witr_hunter_v2_2.py --mode deep

# Custom KB location
python witr_hunter_v2_2.py --kb-path C:\security\my_kb.json

# Disable KB (full investigation)
python witr_hunter_v2_2.py --no-kb
```

### 4. Automate (Optional)
Create batch file `scan.bat`:
```batch
@echo off
cd C:\path\to\witr-hunter
venv\Scripts\activate
python witr_hunter_v2_2.py --kb-skip --mode quick
pause
```

Schedule with Windows Task Scheduler for automated weekly scans.

---

## 🔄 Updating WITR Hunter

### Update from Git:
```bash
cd witr-hunter
git pull origin main
pip install -r requirements.txt --upgrade
```

### Manual update:
1. Download latest release
2. Extract to new folder
3. Copy your Knowledge Base: `~/.witr/knowledge.json`
4. Install dependencies: `pip install -r requirements.txt`

---

## 🗑️ Uninstallation

### Remove WITR Hunter:
```bash
# Deactivate virtual environment
deactivate

# Delete folder
cd ..
rmdir /s witr-hunter
```

### Keep Knowledge Base (optional):
Your KB is at `C:\Users\YourName\.witr\knowledge.json`
- Keep it for future use
- OR delete with: `rmdir /s C:\Users\YourName\.witr`

---

## 💡 Tips

### Performance:
- Use `--mode quick` for routine scans
- Use `--mode deep` only when investigating specific threats
- Enable `--kb-skip` after 3-5 learning runs

### Cost Optimization:
- First 3 runs: Learning mode (full investigation)
- Run 4+: Use `--kb-skip` flag
- Set budget limits: `--budget 0.50`

### Security:
- Never commit `.env` or API keys to Git
- Store KB backups securely
- Review reports regularly

---

## 📞 Need Help?

- **GitHub Issues**: [Report bugs](https://github.com/yourusername/witr-hunter/issues)
- **Discussions**: [Ask questions](https://github.com/yourusername/witr-hunter/discussions)
- **Documentation**: [Read docs](https://github.com/yourusername/witr-hunter/tree/main/docs)

---

**Installation complete! Ready to hunt suspicious activity!** 🛡️
