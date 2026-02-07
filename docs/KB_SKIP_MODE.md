# WITR Hunter 2.2 - KB Skip Mode

## User-Controlled Cost Savings

You're right - the KB should **learn first, optimize later** when YOU decide it's ready!

## The Two Modes

### 1. Learning Mode (Default)
```bash
python witr_hunter_v2_2.py
```

**What it does:**
- Investigates ALL processes (no skips)
- Builds KB confidence scores
- Verifies processes multiple times
- Updates trust/suspicious lists
- **You pay for thoroughness, but KB gets smarter**

**Use when:**
- First 3-5 runs on new system
- After major system changes
- Want maximum security coverage
- Building baseline knowledge

---

### 2. Skip Mode (Opt-in with `--kb-skip`)
```bash
python witr_hunter_v2_2.py --kb-skip
```

**What it does:**
- Checks KB before investigating
- Skips high-confidence trusted processes
- Only investigates unknown/changed items
- **You save 60-85% on costs**

**Use when:**
- KB has 5+ trusted items
- Confidence scores are high (0.75+)
- Want routine cheap monitoring
- System baseline is established

---

## Usage Examples

### Phase 1: Building Intelligence (Runs 1-5)
```bash
# Learning mode - full investigations
python witr_hunter_v2_2.py

# Output:
# 📚 Knowledge Base: LEARNING MODE (building confidence)
# Cost: $0.25
# Trusted items: 8
```

### Phase 2: Cost-Optimized Monitoring (Run 6+)
```bash
# Skip mode - save money
python witr_hunter_v2_2.py --kb-skip

# Output:
# 📚 Knowledge Base: SKIP MODE (cost savings)
# ⏭️ Skipping lmgrd.exe:25734 - Previously verified
# ⏭️ Skipping dispatcher.exe:30950 - Previously verified
# Cost: $0.08 (68% savings!)
```

---

## When to Switch Modes

**Check your KB stats:**
```bash
python knowledge_base.py summary
```

**Ready for skip mode when:**
- ✅ Trusted items: 5+
- ✅ Total investigations: 3+
- ✅ Confidence: 0.75+
- ✅ System stable (no recent changes)

---

## Cost Comparison

### Your SolidWorks Machine Example:

**Runs 1-3 (Learning):**
```
Run 1: $0.23 (learns 5 processes)
Run 2: $0.26 (verifies, adds 3 more)
Run 3: $0.28 (high confidence achieved)
Total: $0.77
KB: 8 trusted processes ready
```

**Runs 4-10 (Skip Mode):**
```
Run 4: python witr_hunter_v2_2.py --kb-skip → $0.08
Run 5: python witr_hunter_v2_2.py --kb-skip → $0.06
Run 6: python witr_hunter_v2_2.py --kb-skip → $0.05
...
Total for 7 runs: $0.49
Savings vs. full investigation: $1.26 (72%)
```

**Total for 10 runs:**
- With KB: $1.26 ($0.77 learning + $0.49 skipping)
- Without KB: $2.50 (10 × $0.25)
- **Saved: $1.24 (50%)**

---

## Best Practices

### 1. Start in Learning Mode
Build confidence before enabling skips:
```bash
# First few runs
python witr_hunter_v2_2.py  # No --kb-skip
python witr_hunter_v2_2.py  # No --kb-skip
python witr_hunter_v2_2.py  # No --kb-skip
```

### 2. Check KB Readiness
```bash
python knowledge_base.py summary

# Look for:
# Trusted items: 5+ ✅
# Investigations: 3+ ✅
# Confidence: High ✅
```

### 3. Enable Skip Mode
```bash
python witr_hunter_v2_2.py --kb-skip
```

### 4. Return to Learning Mode When Needed
```bash
# After system changes, new software installs, etc.
python witr_hunter_v2_2.py  # Back to learning
```

---

## Comparison: Skip vs. No-Skip

| Feature | Learning Mode | Skip Mode |
|---------|--------------|-----------|
| **Cost** | Full ($0.25) | Reduced ($0.05-0.15) |
| **Time** | 3 min | 30 sec |
| **Processes Investigated** | All (15) | New only (1-3) |
| **KB Updates** | Yes | Yes |
| **Security Coverage** | Maximum | Smart (focuses on unknowns) |
| **When to Use** | Building baseline | Routine monitoring |

---

## Smart Workflow

```
New System:
├─ Run 1-3: Learning mode (build KB)
├─ Check: python knowledge_base.py summary
├─ KB ready? (5+ trusted items)
└─ Run 4+: Skip mode (save money)

After Major Change:
├─ New software installed?
├─ System update?
├─ Suspicious activity?
└─ Back to learning mode for 1-2 runs
```

---

## Why This Design?

**Not a bug, it's a feature!**
- You control when to optimize
- KB learns safely (full investigations)
- No premature optimization
- Flexibility for different use cases
- Pay for security when you need it

**The anthropic.com revenue joke:**
- Learning mode: You pay for thorough security ✅
- Skip mode: You save money when confident ✅
- **YOU decide the balance!** ✅

---

## Quick Reference

```bash
# Default: Learning (always investigates)
python witr_hunter_v2_2.py

# Save Money: Skip trusted items
python witr_hunter_v2_2.py --kb-skip

# Check KB Status
python knowledge_base.py summary

# View What's Trusted
python knowledge_base.py list trusted

# Disable KB Entirely
python witr_hunter_v2_2.py --no-kb
```

---

**Now you have full control over when to learn vs. when to save!** 🎯

