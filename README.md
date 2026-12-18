# meaningful-ai

[![tests](https://github.com/Yasind24/meaningful-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/Yasind24/meaningful-ai/actions/workflows/tests.yml)

Practical AI tools I build in the open, for anyone who works with AI.

"Meaningful" is the bar for what goes in here: each tool should make a real decision or task better, keep a human in charge of the judgement, and be honest about what it does not know. No demos for their own sake.

It starts with Claude agent skills. More skills and small tools will follow.

## Claude skills

| Skill | What it does | Example |
| --- | --- | --- |
| [honest-resume](skills/honest-resume/) | Decides whether a job is worth applying to, then builds a tailored, ATS-safe resume from your verified facts only. Nothing invented. | [Fit report](skills/honest-resume/examples/fit-report-example.md) |
| [stress-test](skills/stress-test/) | Red-teams an idea, plan or strategy: the core assumption, failure modes, blind spots, the strongest argument against it, and a verdict. | [SaaS idea](skills/stress-test/examples/side-project-to-saas.md) |
| [blender-scene](skills/blender-scene/) | Turns a description into a re-runnable Blender script, runs it headless, renders a preview and checks sizes before handing it over. | [Low-poly tree](skills/blender-scene/examples/low_poly_tree.py) |
| [metric-audit](skills/metric-audit/) | Checks whether an eval metric, grader or LLM judge can be fooled by fake, trivial or copied outputs before anyone trusts the number. | [Poetry meter score](skills/metric-audit/examples/kural-meter-audit.md) |
| [ai-use-case-triage](skills/ai-use-case-triage/) | Decides whether an enterprise AI idea should be built, piloted, fixed first, stopped, or isn't an AI problem at all. | [Utility use cases](skills/ai-use-case-triage/examples/utility-triage.md) |
| [data-readiness](skills/data-readiness/) | Profiles a table or a folder of documents for gaps, duplicates, broken keys, stale records and personal data, then says if it's ready for AI. | [Churn extract](skills/data-readiness/examples/meter-readiness.md) |
| [model-picker](skills/model-picker/) | Picks the cheapest model that clears your quality bar, from a small bake-off, current prices and honest error bars. | [Email routing](skills/model-picker/examples/email-routing.md) |

## Install a skill

- **Claude apps:** upload a `.skill` file from [skills](skills/) under Settings → Capabilities → Skills.
- **Claude Code:** copy a skill folder into `~/.claude/skills/` (all projects) or `.claude/skills/` in one project.

## Develop

```bash
pip install pypdf pytest
python -m pytest skills
```

After changing a skill folder, rebuild its package from inside `skills/`:

```bash
zip -r <name>.skill <name> -x '*/tests/*' '*/__pycache__/*' '*/examples/*.png'
```

## About

Built by [Mohamed Yasin](https://github.com/Yasind24). Suggestions and issues are welcome. Released under the [MIT License](LICENSE).
