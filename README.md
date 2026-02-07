# 🛡️ WITR Hunter - AI-Powered Security Investigation Tool

**An autonomous AI security analyst that hunts down suspicious activity on your system.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Powered by Claude](https://img.shields.io/badge/Powered%20by-Claude%20AI-blueviolet)](https://www.anthropic.com/)

---

## 🎯 What is WITR Hunter?

WITR Hunter is an AI-powered security tool that doesn't just scan your system—it **hunts**. Using Claude AI, it autonomously investigates running processes, traces suspicious activity, and performs multi-step deep analysis to uncover threats.

Unlike traditional security tools that rely on static rules, WITR Hunter:
- 🧠 **Thinks** like a security analyst
- 🔍 **Investigates** autonomously with multiple tools
- 📚 **Learns** from every scan to avoid repeat work
- 💰 **Saves costs** by remembering what's legitimate

---

## ✨ Key Features

### 🤖 Autonomous AI Investigation
- Multi-step analysis following suspicious leads
- Uses 15+ security tools (witr, netstat, PowerShell cmdlets)
- Adapts investigation depth based on threat level
- Explains findings in plain English

### 📚 Knowledge Base (v2.2)
- **Learns** from every investigation
- **Remembers** verified legitimate processes
- **Skips** known-good items to save costs
- **Tracks** suspicious patterns over time

**Cost Savings:**
- First scan: $0.40 (builds knowledge base)
- Subsequent scans: $0.05-0.15 (60-87% savings!)

### 🎚️ Three Investigation Modes
- **Quick**: Fast triage (Haiku model, ~$0.10)
- **Standard**: Balanced analysis (Sonnet, ~$0.40)
- **Deep**: Thorough investigation (Sonnet, unlimited depth)

### 🧠 Threat-Aware Budgeting
- Automatically increases budget for real threats
- Never abandons active investigations
- Optimizes costs on benign findings

---

## 🚀 Quick Start

### Prerequisites
- Windows (tested on Windows 11)
- Python 3.8+
- [witr](https://github.com/joshfinley/witr) CLI tool
- Anthropic API key ([get one here](https://console.anthropic.com/))

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/witr-hunter.git
cd witr-hunter

# Install dependencies
pip install -r requirements.txt

# Set your API key
set ANTHROPIC_API_KEY=your_api_key_here

# Run your first scan
python witr_hunter_v2_2.py
```

---

## 📖 Usage

### Basic Scan
```bash
python witr_hunter_v2_2.py
```

### Investigation Modes
```bash
# Quick scan (fast, low cost)
python witr_hunter_v2_2.py --mode quick

# Standard scan (balanced)
python witr_hunter_v2_2.py --mode standard

# Deep investigation (thorough)
python witr_hunter_v2_2.py --mode deep
```

### Knowledge Base Control
```bash
# Learning mode (builds KB, doesn't skip)
python witr_hunter_v2_2.py

# Cost-saving mode (skips trusted processes)
python witr_hunter_v2_2.py --kb-skip

# Disable KB entirely
python witr_hunter_v2_2.py --no-kb
```

### View Knowledge Base Stats
```bash
# Summary
python knowledge_base.py summary

# List trusted processes
python knowledge_base.py list trusted

# List suspicious processes
python knowledge_base.py list suspicious

# Export KB
python knowledge_base.py export
```

---

## 💡 How It Works

### 1. Initial Reconnaissance
WITR Hunter scans your system using:
- **witr** - Process integrity checking
- **netstat** - Network connections
- **PowerShell cmdlets** - Process details, signatures, parent processes

### 2. AI Analysis
Claude AI analyzes findings and decides:
- What's suspicious?
- What tools to use next?
- How deep to investigate?

### 3. Autonomous Investigation
The AI performs multi-step investigation:
- Traces process genealogy
- Checks digital signatures
- Analyzes network behavior
- Correlates suspicious patterns

### 4. Learning & Reporting
Results are:
- Saved to JSON report
- Added to Knowledge Base
- Summarized in plain English

**Next scan:** KB skips verified items, focuses on new threats!

---

## 📊 Example Output

```
🚀 WITR Hunter v2.2 - Autonomous AI Security Investigation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 Knowledge Base: SKIP MODE (cost savings)
📚 Checking Knowledge Base for trusted processes to skip...
   ⏭️  Skipping lmgrd:25734 - Previously verified as trusted
   ⏭️  Skipping dispatcher:30950 - Previously verified as trusted
   ⏭️  Skipping services:49678 - Previously verified as trusted

💰 Total cost saved by Knowledge Base: $0.33
⚡ 3 process(es) skipped

🔍 Starting autonomous investigation...

┌─ Investigation Turn 1/15 ─────────────────────────────────┐
│ 🧠 AI Decision: Check unknown process on port 8080       │
│ 🛠️  Tool: Get-Process -Id 12345 | Select-Object *       │
│ ⚡ Threat Level: MEDIUM                                   │
└───────────────────────────────────────────────────────────┘

[... investigation continues ...]

✅ Investigation complete
💰 Cost: $0.08 (saved $0.33 via KB)
📊 Report: witr_hunter_v2_1_report_20260207_044701.json
```

---

## 🏗️ Project Structure

```
witr-hunter/
├── witr_hunter_v2_2.py      # Main application (latest)
├── knowledge_base.py         # Knowledge Base module
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── LICENSE                   # MIT License
├── CHANGELOG.md              # Version history
├── docs/
│   ├── KB_SKIP_MODE.md      # KB usage guide
│   └── README_v2_2.md       # Detailed v2.2 docs
└── examples/
    └── example_reports/      # Sample investigation reports
```

---

## ⚙️ Configuration

### Environment Variables
```bash
# Required
set ANTHROPIC_API_KEY=your_api_key_here

# Optional
set WITR_HUNTER_KB_PATH=C:\custom\path\knowledge.json
```

### Command Line Options
```
--mode {quick,standard,deep}  Investigation depth
--kb-skip                      Enable cost-saving mode
--no-kb                        Disable Knowledge Base
--kb-path PATH                 Custom KB location
--budget AMOUNT               Max investigation cost
--budget-strategy {smart,strict,unlimited}
--exclude-event-logs          Skip event log analysis
```

---

## 🔒 Security & Privacy

### Data Storage
- Knowledge Base stored locally at `~/.witr/knowledge.json`
- Reports saved locally as JSON files
- SHA-256 integrity verification prevents tampering
- No data sent to cloud (except API calls to Anthropic)

### API Security
- API key required for Claude AI
- Costs: ~$0.05-0.40 per scan (depending on mode)
- All API calls are logged for transparency

### Permissions Required
- PowerShell execution (for system cmdlets)
- witr CLI access
- Network enumeration (netstat)

---

## 💰 Cost Analysis

### Without Knowledge Base (Traditional Scanning)
```
Week 1: $0.40
Week 2: $0.40 (same processes!)
Week 3: $0.40 (same processes!)
Week 4: $0.40 (same processes!)
─────────────────
Total: $1.60
```

### With Knowledge Base (WITR Hunter v2.2)
```
Week 1: $0.40 (builds KB)
Week 2: $0.08 (skips 12/15)
Week 3: $0.03 (skips 14/15)
Week 4: $0.00 (skips all)
─────────────────
Total: $0.51 (68% savings!)
```

**The more you scan, the more you save!**

---

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup
```bash
git clone https://github.com/yourusername/witr-hunter.git
cd witr-hunter
pip install -r requirements.txt
```

### Running Tests
```bash
# Test basic scan
python witr_hunter_v2_2.py --mode quick

# Test KB functionality
python knowledge_base.py summary
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **[witr](https://github.com/joshfinley/witr)** by Josh Finley - The "Why is this running?" tool that powers our process analysis
- **[Anthropic](https://www.anthropic.com/)** - Claude AI makes autonomous investigation possible
- **Community contributors** - Thank you for making this better!

---

## 📚 Documentation

- [Changelog](CHANGELOG.md) - Version history
- [Knowledge Base Guide](docs/KB_SKIP_MODE.md) - KB usage details
- [Detailed v2.2 Documentation](docs/README_v2_2.md) - Full feature documentation

---

## ⚠️ Disclaimer

WITR Hunter is a security analysis tool intended for **authorized use only**. Always obtain proper authorization before scanning systems you don't own. The authors are not responsible for misuse.

---

## 🐛 Found a Bug?

Please [open an issue](https://github.com/yourusername/witr-hunter/issues) with:
- Steps to reproduce
- Expected vs actual behavior
- Your environment (Windows version, Python version)
- Relevant log excerpts

---

## 🌟 Star History

If you find WITR Hunter useful, please consider giving it a star! ⭐

---

**Built with 🧠 by the community | Powered by Claude AI**
