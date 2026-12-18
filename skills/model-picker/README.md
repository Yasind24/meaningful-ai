# model-picker

A Claude skill that picks the cheapest AI model that is good enough for a specific task. It agrees a quality bar with you, runs a small bake-off on real test cases, looks up current prices, and compares pass rates (with 95% intervals, so a lucky streak doesn't win), p95 latency and monthly cost.

See [an example run](examples/email-routing.md) (made-up models and prices).

## Install

- **Claude Code:** copy the `model-picker` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `model-picker.skill` under Settings → Capabilities → Skills.

## Use

> Which model should we use to classify support tickets? We get 50k a day.

> Would a smaller model do for this summariser? What would it save?

The picker works on its own too:

```bash
python scripts/pick.py results.jsonl prices.json --requests-per-day 20000 --bar 0.9 --p95-ms 3000
```
