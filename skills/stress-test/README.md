# stress-test

A Claude skill that red-teams an idea, plan or strategy before you commit to it: the buried core assumption, the most likely failure modes, blind spots, the strongest argument against it, and a verdict of **Fragile**, **Risky but workable** or **Structurally sound**. No compliments first.

See [an example run](examples/side-project-to-saas.md).

## Install

- **Claude Code:** copy the `stress-test` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `stress-test.skill` under Settings → Capabilities → Skills.

## Use

> /stress-test our plan to move all reporting to a semantic layer by Q2

> What could go wrong with this pricing change?

After the critique, ask for repair mode (`scripts/fix_it.py`) to turn each failure into a mitigation and a test.
