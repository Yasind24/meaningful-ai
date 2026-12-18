---
name: ai-use-case-triage
description: Decide whether an enterprise AI use case is worth doing, should be piloted, needs its data or process fixed first, or should not be AI at all, by scoring it on value, data, feasibility, risk and adoption with evidence and hard gates. Use whenever someone pitches, ranks or reviews AI or GenAI use cases, builds an AI roadmap or backlog, asks "should we use AI for this", "where do we start with AI", or compares a list of AI ideas, even if they do not say "triage".
---

# AI use case triage

Most enterprise AI use cases fail for boring reasons that were visible on day one: the data is not there, nobody owns the decision the model would inform, a rules engine would have done it for a tenth of the cost, or the people meant to use it never asked for it. Workshops still produce long lists of ideas ranked by excitement.

This skill ranks them by evidence instead. Its most useful output is often "not AI" or "fix the data first", said early and plainly.

The person, or their client, owns the decision. You make the trade-offs visible and say where the evidence is thin.

## Files

- `references/rubric.md`: what each score from 1 to 5 means for each dimension, the questions to ask, and the gates.
- `scripts/triage.py`: turns a scored use case (JSON) into a verdict, the weakest link and next steps. Scores one file or a whole list and ranks it.
- `examples/utility-use-cases.json` and `examples/utility-triage.md`: three energy and utilities use cases triaged end to end.

## Step 1: Write the use case down properly

For each idea get one paragraph that names: the **decision or task** it changes, **who** does it today and how, **how often**, and **what better looks like** in a number (hours, cost, error rate, revenue, risk). If nobody can name the decision, stop there: that is the finding.

## Step 2: Ask the gate questions first

Gates end the discussion before scoring. Ask them in order (details in `references/rubric.md`):

1. **Is AI needed?** Could a rule, a report, a form or a process change get most of the value? If yes, the verdict is **Not AI**, and say what would work instead.
2. **Can we get the data?** Is the data needed for this collected at all, and is there a legal path to use it? If no, the verdict is **Stop** until that changes.
3. **Is a wrong answer tolerable?** If an error can hurt someone, break a law or cost a lot, is there a human who checks outputs before they act? If not, and none can be added, **Stop**.

## Step 3: Score five dimensions, with evidence

Score each from 1 to 5 using the rubric, and write one line of evidence for every score. A score without evidence is a guess; mark it `"evidence": "assumed"`, and the script will count it as a confidence gap.

| Dimension | The question |
| --- | --- |
| `value` | How much does the number move, and does anyone budget-holding care? |
| `data` | Is the data available, clean enough, labelled where needed, and owned by someone? |
| `feasibility` | Has this been done before with current tools, at this scale, in this kind of system? |
| `risk` | How well controlled are the risks: errors, bias, privacy, regulation, security? (5 = well controlled) |
| `adoption` | Will the people who must use it actually change how they work? |

## Step 4: Run the script

Write the use case as JSON (see the example file for the shape), then:

```bash
python <skill-dir>/scripts/triage.py use_case.json        # one use case or a list
python <skill-dir>/scripts/triage.py use_cases.json --md  # markdown table for a deck or doc
```

Verdicts:

- **Not AI** or **Stop**: a gate failed.
- **Fix first**: any dimension is 1, or `data` is 2. The idea may be good; something specific must change before spending on models.
- **Pilot**: the total is decent but some scores are assumed or a dimension is 2. Run a small, time-boxed test of the weakest link.
- **Build**: every dimension is 3 or more, the total is 19 or more, and no more than one score is assumed.

## Step 5: Report

For each use case, short:

1. **Verdict** and one sentence on why.
2. **Weakest link:** the lowest score and what would raise it.
3. **Next step:** one concrete action with an owner type and a time box (for example, "data owner pulls six months of work orders, 2 weeks").
4. **What we assumed:** every score without evidence.

For a list, lead with the ranked table, then the shortlisted ones in detail. Call out any idea that looks exciting but scored poorly, and why, because that is where the room will push back.

## Boundaries

- Do not invent ROI figures. If value is unknown, score it 2 with `"evidence": "assumed"` and make measuring it the next step.
- Do not name vendors or products as the answer unless asked. Triage is about whether, not which.
- Regulatory notes are pointers, not legal advice. Say who should check them.
