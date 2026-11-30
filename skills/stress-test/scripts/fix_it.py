#!/usr/bin/env python3
"""
fix_it.py — Post stress-test repair mode.

After a stress-test, call this script to switch Claude into repair mode.
It prints a structured prompt that reorients Claude from adversary to architect,
addressing each failure mode surfaced in the stress-test.

Usage: python fix_it.py
"""

print("""
=== /fix-it MODE ===

You have completed a stress-test. Now switch to repair mode.

For each failure mode surfaced:
1. State the failure clearly (one line)
2. Propose the minimum viable mitigation — not a full solution, just the intervention that neutralizes the risk
3. Identify what assumption needs to change, or what validation is needed before proceeding

Format:
🔴 [Failure] → 🛠️ [Mitigation] → ✅ [Validation needed]

Do not re-litigate the critique. Build forward from it.
""")
