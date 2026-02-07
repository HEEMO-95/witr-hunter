# Contributing to WITR Hunter

Thank you for your interest in contributing to WITR Hunter! This document provides guidelines and information for contributors.

## 🎯 Ways to Contribute

### 1. Report Bugs
- Check [existing issues](https://github.com/yourusername/witr-hunter/issues) first
- Use the bug report template
- Include:
  - Steps to reproduce
  - Expected vs actual behavior
  - Your environment (Windows version, Python version)
  - Relevant log excerpts or reports

### 2. Suggest Features
- Open an issue with the "enhancement" label
- Describe the use case
- Explain how it improves security analysis

### 3. Submit Code
- Fork the repository
- Create a feature branch
- Make your changes
- Submit a pull request

### 4. Improve Documentation
- Fix typos, clarify explanations
- Add examples or use cases
- Translate documentation

---

## 🛠️ Development Setup

### Prerequisites
- Windows 10/11
- Python 3.8+
- Git
- [witr](https://github.com/joshfinley/witr) installed
- Anthropic API key

### Setup Steps
```bash
# Clone your fork
git clone https://github.com/yourusername/witr-hunter.git
cd witr-hunter

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set API key
set ANTHROPIC_API_KEY=your_key_here

# Run tests
python witr_hunter_v2_2.py --mode quick
```

---

## 📝 Code Guidelines

### Python Style
- Follow PEP 8
- Use descriptive variable names
- Add docstrings to functions
- Keep functions focused (single responsibility)

### Example:
```python
def analyze_process(pid: int, name: str) -> Dict[str, Any]:
    """
    Analyze a single process for suspicious behavior.

    Args:
        pid: Process ID
        name: Process name

    Returns:
        Dict containing analysis results
    """
    # Implementation here
    pass
```

### Security Considerations
- Never hardcode API keys
- Sanitize user inputs
- Validate command outputs before execution
- Use least privilege principles

### AI Prompt Engineering
When modifying AI prompts:
- Be specific and clear
- Provide examples of expected output
- Include security context
- Test with multiple scenarios

---

## 🔍 Testing

### Manual Testing
```bash
# Test each mode
python witr_hunter_v2_2.py --mode quick
python witr_hunter_v2_2.py --mode standard
python witr_hunter_v2_2.py --mode deep

# Test KB functionality
python witr_hunter_v2_2.py
python witr_hunter_v2_2.py --kb-skip

# Test KB CLI
python knowledge_base.py summary
python knowledge_base.py list trusted
```

### Test Cases to Cover
- [ ] Fresh installation (no KB)
- [ ] KB learning phase
- [ ] KB skip mode
- [ ] Different Windows versions
- [ ] Various process types (system, user, services)
- [ ] Error handling (invalid commands, API failures)

---

## 📋 Pull Request Process

### 1. Before Submitting
- [ ] Code follows style guidelines
- [ ] Tested on Windows 10/11
- [ ] Documentation updated (if needed)
- [ ] No API keys or sensitive data committed
- [ ] Changelog updated (for significant changes)

### 2. PR Description Should Include:
- What does this PR do?
- Why is this change needed?
- How was it tested?
- Any breaking changes?
- Related issues (if any)

### 3. PR Review Process
- Maintainer will review within 1 week
- Address feedback and comments
- Once approved, PR will be merged

---

## 🐛 Bug Fix Guidelines

### Small Bugs (typos, minor fixes)
- Fix directly in a PR
- Include test case if applicable

### Major Bugs (security, crashes)
1. Open an issue first
2. Discuss approach with maintainers
3. Submit PR with fix
4. Include regression test

---

## ✨ Feature Development

### Proposing New Features
1. Open an issue with "enhancement" label
2. Describe the feature and use case
3. Wait for maintainer feedback
4. Once approved, start development

### Feature Development Process
1. Create feature branch: `git checkout -b feature/feature-name`
2. Implement feature
3. Add documentation
4. Test thoroughly
5. Submit PR

### Feature Ideas Welcome:
- Linux/macOS support
- Additional security tools integration
- Machine learning threat detection
- Cloud KB sync
- Team collaboration features
- GUI/web interface

---

## 📖 Documentation

### Where to Add Docs:
- **README.md** - Quick start, overview
- **docs/README_v2_2.md** - Detailed feature documentation
- **docs/KB_SKIP_MODE.md** - KB-specific guides
- **CHANGELOG.md** - Version history
- **Code comments** - Complex logic explanations

### Documentation Style:
- Use clear, simple language
- Include code examples
- Add visual separators for readability
- Use emojis sparingly for section headers

---

## 🏗️ Architecture Overview

### Core Components:

**witr_hunter_v2_2.py**
- Main application logic
- AI conversation management
- Command execution and validation
- Report generation

**knowledge_base.py**
- Persistent storage (JSON)
- Trust/suspicious list management
- Statistics tracking
- Integrity verification

### Flow:
```
User runs WITR Hunter
    ↓
Initial scan (witr, netstat)
    ↓
Check Knowledge Base (skip if trusted)
    ↓
AI analyzes findings
    ↓
Autonomous investigation (multi-step)
    ↓
Update Knowledge Base
    ↓
Generate report
```

---

## 🔐 Security Disclosure

Found a security vulnerability?

**DO NOT** open a public issue.

Instead:
1. Email: [your-email@example.com]
2. Include:
   - Vulnerability description
   - Steps to reproduce
   - Potential impact
3. We'll respond within 48 hours

---

## 📜 Code of Conduct

### Our Standards:
- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions

### Unacceptable Behavior:
- Harassment or discrimination
- Trolling or insulting comments
- Publishing private information
- Other unprofessional conduct

---

## 🎓 Learning Resources

### Understanding WITR Hunter:
1. Read [README.md](README.md) first
2. Review [CHANGELOG.md](CHANGELOG.md) for version history
3. Check [docs/](docs/) for detailed guides
4. Run examples and examine reports

### AI Development:
- [Anthropic API Documentation](https://docs.anthropic.com/)
- [Claude Tool Use Guide](https://docs.anthropic.com/claude/docs/tool-use)

### Security Concepts:
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Windows Security](https://learn.microsoft.com/en-us/windows/security/)

---

## 📞 Getting Help

- **Issues**: [GitHub Issues](https://github.com/yourusername/witr-hunter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/witr-hunter/discussions)
- **Email**: [your-email@example.com]

---

## 🙏 Recognition

Contributors will be:
- Listed in CHANGELOG.md for their contributions
- Mentioned in release notes
- Added to contributors list (if significant contributions)

---

Thank you for contributing to WITR Hunter! Together we're making security analysis smarter and more accessible. 🛡️
