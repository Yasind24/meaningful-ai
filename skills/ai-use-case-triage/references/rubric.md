# Triage rubric

## Gates (ask before scoring)

| Gate | Question | Fails when | Verdict |
| --- | --- | --- | --- |
| `needs_ai` | Could rules, a report, search, a form or a process change get 80% of the value? | `false` | Not AI |
| `data_access` | Is the needed data collected, and is there a legal and contractual path to use it for this? | `false` | Stop |
| `error_tolerable` | If outputs are wrong, is the harm small, or does a human check before anyone acts? | `false` | Stop |

Signs it is not an AI problem: the logic can be written down as a short list of rules; the inputs are already structured and the "insight" is a sum or a threshold; the real problem is that nobody looks at the existing report; the process has no owner.

## Dimensions (1 to 5)

### value
1. No measurable outcome, or nobody with a budget cares.
2. Plausible benefit, not yet sized.
3. Sized benefit that matters to one team.
4. Sized benefit a business unit head would put in their plan.
5. Large, measured benefit tied to a top company priority (cost, safety, revenue, regulation).

Ask: what number moves, by how much, and who said so?

### data
1. Data not collected, or locked in a system nobody can extract from.
2. Exists but scattered, poor quality, no owner, or needs labels nobody has.
3. Available and usable with a few weeks of cleaning; an owner exists.
4. Clean, documented, historical depth is enough, labels exist or are not needed.
5. Production-grade pipeline already feeds other analytics.

Ask: show me one row. How far back does it go? Who fixes it when it breaks?

### feasibility
1. Research problem; no evidence anyone has done it.
2. Done elsewhere, but not at this scale, latency or in a system like ours.
3. Common pattern with current models and tools; some integration risk.
4. Well-trodden pattern; the team has done similar work.
5. Off-the-shelf capability; mostly configuration.

### risk (5 = well controlled)
1. Errors could cause harm or legal breach, and no control is in place.
2. Significant risk (privacy, bias, regulatory, safety) with controls only planned.
3. Moderate risk with a named human check and logging.
4. Low impact of errors, or strong controls tested.
5. Errors are cheap and easy to spot, or the output is advisory with full review.

Ask: what is the worst realistic wrong answer, and who catches it?

### adoption
1. Users were not consulted and the tool works against their incentives.
2. Users are neutral; it adds a step to their day.
3. Users asked for it, or a manager will make it part of the process.
4. Fits into a tool they already use; saves them visible time.
5. Users are pulling for it and helped design it.

## Verdict rules (what `scripts/triage.py` does)

1. A failed gate gives **Not AI** (`needs_ai`) or **Stop** (`data_access`, `error_tolerable`).
2. Any dimension at 1, or `data` at 2: **Fix first**.
3. All dimensions 3 or more, total 19 or more (out of 25), and at most one assumed score: **Build**.
4. Otherwise, total 13 or more: **Pilot**. Below 13: **Fix first**.

Ranking within a verdict uses the total, then the lowest single score, then the number of assumed scores (fewer is better).
