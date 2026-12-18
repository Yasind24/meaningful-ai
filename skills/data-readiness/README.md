# data-readiness

A Claude skill that checks whether a table or a folder of documents is ready to feed an AI, ML or RAG system. It profiles the data locally for gaps, duplicates, broken keys, rare or missing labels, staleness and personal data, then writes a **Ready**, **Ready with fixes** or **Not ready** verdict with the fixes and who should own them.

See [a churn-model extract profiled](examples/meter-readiness.md).

## Install

- **Claude Code:** copy the `data-readiness` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `data-readiness.skill` under Settings → Capabilities → Skills.

## Use

> Is this customer extract good enough to build a churn model on?

> We want a chatbot over our policy documents. Here's the folder.

The profiler works on its own too, with no dependencies:

```bash
python scripts/profile_data.py table data.csv --key id --target label --time date
python scripts/profile_data.py docs ./documents/
```
