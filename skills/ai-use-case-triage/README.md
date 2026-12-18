# ai-use-case-triage

A Claude skill that decides whether an enterprise AI use case should be **built**, **piloted**, **fixed first**, **stopped**, or is **not an AI problem at all**. It asks three gate questions, scores value, data, feasibility, risk and adoption from 1 to 5 with a line of evidence each, and names the weakest link and the next concrete step.

Built from consulting practice, where the most useful thing to say about an exciting idea is often "the data isn't there yet" or "a postcode lookup does this".

See [three utility use cases triaged](examples/utility-triage.md).

## Install

- **Claude Code:** copy the `ai-use-case-triage` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `ai-use-case-triage.skill` under Settings → Capabilities → Skills.

## Use

> Here are the 12 AI ideas from yesterday's workshop. Which ones should we actually do?

> Should we use GenAI for invoice matching?

The scoring script works on its own too:

```bash
python scripts/triage.py use_cases.json --md
```
