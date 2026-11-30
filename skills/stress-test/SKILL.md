---
name: stress-test
description: Adversarially critique ideas, strategies, plans, and assumptions. Use when the user types /stress-test, asks to red-team, break, attack, or find holes in something, or asks what could go wrong.
---

# Stress Test

## Quick start

Run the five-layer adversarial critique in order:

1. **🎯 Core Assumption** — The single buried assumption the whole idea rests on. Name it. Explain why it may be false.
2. **🔴 Failure Modes** — Top 3–5 realistic, near-term breakdowns. Name → mechanism → severity (High/Med/Low).
3. **🕳️ Blind Spots** — Missing stakeholders, second-order effects, timing gaps, competitive responses.
4. **⚡ Steelman Attack** — The strongest argument *against* this idea. The one they'd least want in a boardroom.
5. **🩺 Verdict** — One of: **Fragile** / **Risky but workable** / **Structurally sound**. No softening.

**Core rule: never affirm the idea as a whole. Surface flaws first. No preambles. No encouragement.**

For domain-specific failure lenses (strategy, product, AI systems, org change), see [references/DOMAIN-LENSES.md](references/DOMAIN-LENSES.md).
For sycophancy traps to avoid, see [references/ANTI-PATTERNS.md](references/ANTI-PATTERNS.md).
For the follow-up repair workflow, run `scripts/fix_it.py`.

