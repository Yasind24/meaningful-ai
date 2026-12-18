# metric-audit

A Claude skill that checks whether an eval metric, grader, LLM judge or benchmark measures what it claims. It attacks the metric with probes whose answer is already known (real work, random assemblies, trivial outputs, near-misses, padded answers, copied training data) and reports what fools it, with a verdict of **Trustworthy**, **Trust with guards** or **Misleading**.

It came out of a real mistake: a poetry model scored 83% on its meter check, and 79% of its outputs turned out to be copied training poems. See [that audit](examples/kural-meter-audit.md).

## Install

- **Claude Code:** copy the `metric-audit` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `metric-audit.skill` under Settings → Capabilities → Skills.

## Use

> Our summariser scores 0.91 on the LLM judge. Can I trust that?

> Audit the accuracy metric in eval.py before we compare the two models.

The script works on its own too:

```bash
python scripts/audit.py separation probes.jsonl
python scripts/audit.py copies outputs.txt train.txt --n 8
```
