# WITR Hunter v2.2 - Knowledge Base Release 🎉

**The AI security tool that learns from every investigation!**

---

## 🆕 What's New

### Knowledge Base - The Game Changer
WITR Hunter v2.2 introduces persistent security intelligence that remembers what you've investigated before:

- **Trust List** - Verified legitimate processes automatically skipped
- **Suspicious List** - Potentially dangerous processes tracked over time
- **Lessons Learned** - Insights captured from every investigation
- **Statistics Tracking** - Monitor cost savings and efficiency

### Cost Savings
- **First scan:** $0.40 (builds knowledge base)
- **Subsequent scans:** $0.05-0.15 (60-87% savings!)

After 10 scans with KB, you've saved ~$2.34 in API costs compared to traditional scanning!

---

## ✨ Key Features

### 🤖 Autonomous AI Investigation
- Multi-step analysis following suspicious leads
- Uses 15+ security tools (witr, netstat, PowerShell)
- Adapts investigation depth based on threat level
- Explains findings in plain English

### 🎚️ Three Investigation Modes
- **Quick**: Fast triage (Haiku, ~$0.10)
- **Standard**: Balanced analysis (Sonnet, ~$0.40)
- **Deep**: Thorough investigation (Sonnet, unlimited depth)

### 🧠 Threat-Aware Budgeting
- Automatically increases budget for real threats
- Never abandons active investigations
- Optimizes costs on benign findings

---

## 📦 Installation

### Quick Start
```bash
# Clone repository
git clone https://github.com/yourusername/witr-hunter.git
cd witr-hunter

# Install dependencies
pip install -r requirements.txt

# Set API key
set ANTHROPIC_API_KEY=your_api_key_here

# Run first scan
python witr_hunter_v2_2.py
```

### Requirements
- Windows 10/11
- Python 3.8+
- [witr](https://github.com/joshfinley/witr) CLI tool
- Anthropic API key

See [INSTALLATION.md](docs/INSTALLATION.md) for detailed instructions.

---

## 📖 Usage Examples

### Basic Scan
```bash
python witr_hunter_v2_2.py
```

### Cost-Saving Mode (After KB builds)
```bash
python witr_hunter_v2_2.py --kb-skip
```

### Quick Scan (Low Cost)
```bash
python witr_hunter_v2_2.py --mode quick
```

### Deep Investigation
```bash
python witr_hunter_v2_2.py --mode deep
```

---

## 📊 What's Included

### Core Files
- `witr_hunter_v2_2.py` - Main application
- `knowledge_base.py` - Knowledge Base module
- `requirements.txt` - Python dependencies

### Documentation
- `README.md` - Project overview
- `docs/INSTALLATION.md` - Detailed install guide
- `docs/KB_SKIP_MODE.md` - KB usage guide
- `docs/README_v2_2.md` - Full v2.2 documentation
- `CHANGELOG.md` - Version history
- `CONTRIBUTING.md` - Contributor guidelines

### Examples
- `examples/example_reports/` - Sample investigation reports

---

## 🔄 Upgrade from Previous Versions

WITR Hunter v2.2 is fully backward compatible. Simply update your files:

```bash
cd witr-hunter
git pull origin main
pip install -r requirements.txt --upgrade
```

Your existing setup will work seamlessly with the new Knowledge Base feature!

---

## 💡 How It Works

```
Initial Scan → Check Knowledge Base → Skip Trusted Processes →
AI Analyzes Findings → Autonomous Investigation → Update KB → Report
```

**First run:** Full investigation, builds KB
**Subsequent runs:** Skips known-good, focuses on new threats

---

## 🎯 Performance Comparison

| Metric | v2.1 | v2.2 (1st run) | v2.2 (2nd+ run) |
|--------|------|----------------|-----------------|
| Cost | $0.40 | $0.40 | $0.05-0.15 ✅ |
| Time | 3 min | 3 min | 30 sec ✅ |
| Processes | 15 | 15 | 1-3 ✅ |

---

## 🔒 Security

- Knowledge Base stored locally at `~/.witr/knowledge.json`
- SHA-256 integrity verification prevents tampering
- No sensitive data sent to cloud (except Claude API calls)
- All reports saved locally as JSON

---

## 🐛 Known Issues

None currently. Please report issues at:
https://github.com/yourusername/witr-hunter/issues

---

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [witr](https://github.com/joshfinley/witr) by Josh Finley
- [Anthropic](https://www.anthropic.com/) for Claude AI
- All contributors and users!

---

## 📚 Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Knowledge Base Usage](docs/KB_SKIP_MODE.md)
- [Full Documentation](docs/README_v2_2.md)
- [Changelog](CHANGELOG.md)

---

**Download the latest release and start hunting suspicious activity today!** 🛡️

Built with 🧠 by the community | Powered by Claude AI
