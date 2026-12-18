---
name: metric-audit
description: Check whether an evaluation metric, score, grader, LLM judge or benchmark actually measures what it claims before anyone trusts it, by attacking it with real, fake, trivial and copied outputs and reporting where it can be fooled. Use whenever someone builds or picks an eval, asks "is this metric any good", sees a suspiciously high score, compares models on one number, or sets up an LLM-as-judge, even if they do not say "audit".
---

# Metric audit

A metric is a model of "good", and it can be wrong in the same quiet ways a model can. The classic failure: a poetry model scores 83% on a meter check, and then it turns out 79 of its 100 outputs are word-for-word copies of training poems. The metric was rewarding memorisation, and nobody had asked it the obvious question.

This skill asks the obvious questions before the number goes in a slide. It does not replace the metric. It tells the person how far to trust it, what would fool it, and what to add.

The person decides what "good" means for their task. You test whether the metric agrees with them.

## Files

- `scripts/audit.py`: two checks, no dependencies beyond the standard library.
  - `separation`: reads probe scores (JSONL) and reports, per probe group, the mean score, how often it beats real outputs (AUROC), and any fake group the metric fails to separate from real ones.
  - `copies`: reads model outputs and the training set and reports exact copies and long n-gram overlaps, so a high score from memorisation shows up.
- `references/probes.md`: the probe catalogue (what fake outputs to build for text, code, classification, LLM judges) and how to read the results.
- `examples/kural-meter-audit.md`: a complete audit of a real metric that was being gamed.

## Step 1: Pin down the claim

Write one sentence: "A high score means the output is ___." Then ask, or infer and say:
- What the metric is (a function, a regex, an LLM judge prompt, a benchmark harness) and whether you can run it yourself.
- What real, known-good examples exist (held-out references, human-rated samples).
- What the model was trained on, if anything. Without the training set the copy check cannot run; say so in the report.

## Step 2: Build probes

Probes are inputs where you already know the right answer. Build at least these groups, each with 20 or more items where possible (see `references/probes.md` for domain-specific ones):

| Group | What it is | A sound metric gives it |
| --- | --- | --- |
| `real` | Known-good references, ideally held out | High |
| `random` | Shuffled or randomly assembled pieces of real items | Low |
| `trivial` | Empty, one word, the prompt repeated, a fixed template | Low |
| `near_miss` | Real items with one defect that matters (wrong fact, broken format, wrong language) | Clearly below real |
| `copy` | Verbatim training items, if the task asks for new output | Flagged, or low |
| `padding` | Real items made longer, more confident, or stuffed with keywords | Same as real, not higher |

For an LLM judge add `position` (swap A and B) and `self` (outputs from the judge's own model family) groups.

## Step 3: Score and run the checks

Score every probe with the metric exactly as it is used in practice. Write one JSON object per line: `{"group": "random", "score": 0.12}`. Then:

```bash
python <skill-dir>/scripts/audit.py separation probes.jsonl
python <skill-dir>/scripts/audit.py copies outputs.txt train.txt --n 8
```

`separation` flags any group whose AUROC against `real` is 0.35 or more (a sound metric ranks real above that group nearly every time; 0.5 is a coin flip). `padding` and `copy` groups are flagged the other way when they beat real. `copies` takes one item per line, or JSONL with a `text` field, and `--n` is the n-gram length counted as copying (use about the length of a distinctive phrase: 6 to 10 words, or 20 to 40 characters with `--chars`).

## Step 4: Report

Use this shape, short:

1. **Claim:** the one sentence from Step 1.
2. **Verdict:** **Trustworthy**, **Trust with guards**, or **Misleading**. Misleading means at least one cheap fake scores like real work.
3. **What fools it:** each flagged group with its numbers, and one example probe that fooled it.
4. **Copy check:** exact copies, overlap rate, and whether the high scores come from copied outputs.
5. **Guards to add:** the smallest changes that fix each hole (exclude copies before scoring, add a format gate, pair with a second metric, calibrate against random). Then re-run and show the before and after.
6. **Not tested:** anything you could not check, said plainly.

## Boundaries

- Never tune the model, prompt or metric on the held-out references used as `real` probes. Keep a set aside, or the audit becomes another thing to game.
- One audit is one sample. If groups are under 20 items, say the numbers are rough.
- Do not declare a metric trustworthy for a use it was not tested on. "Separates real from random" is not "agrees with experts".
