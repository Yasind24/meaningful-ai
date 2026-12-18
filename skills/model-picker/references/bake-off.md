# Running a fair bake-off

## Test cases

- Take real inputs, not invented ones. Sample across the variety you see in production: short and long, clean and messy, common and rare.
- Over-sample the hard cases on purpose (ambiguous inputs, mixed languages, missing fields, adversarial users), and report the hard-case pass rate separately if it matters.
- Write the expected answer or the grading rule before running any model, so nobody grades towards the model they like.
- Keep personal data out, or use only providers approved for it.

## How many cases

| Cases | Width of a 95% interval around 90% |
| --- | --- |
| 20 | about ±15 points |
| 30 | about ±12 points |
| 100 | about ±6 points |
| 300 | about ±3.5 points |

If two models are 3 points apart on 30 cases, you have not shown either is better. Either add cases or pick on cost.

## Grading

- Prefer checks a script can do: exact label, valid JSON with the right fields, the number within tolerance, the SQL returns the right rows.
- For open-ended output use a short rubric with pass or fail criteria, and have a human grade a sample to confirm the grader.
- An LLM judge is a model too. Swap answer order, watch for length bias, and check it against human grades before trusting it.

## Fairness traps

- **Prompt tuned for one model.** A prompt polished on the large model can make the small one look worse than it is. Give each candidate a short round of prompt fixes, or use one neutral prompt for all.
- **Temperature and settings.** Use the settings you would use in production, the same for all.
- **Hidden costs.** Reasoning or "thinking" tokens are billed as output on many models. Use the token counts the API reports.
- **Latency.** Measure from the same region and at a realistic time of day. Report p95, not average: users feel the slow ones.
- **Caching and batch.** If the workload can use prompt caching or batch pricing, price with those, and say so.

## Beyond the bake-off

- Rate limits and quotas at your volume.
- Data residency and retention terms.
- Whether the model version is pinned or can change under you.
- Exit cost: how hard it is to switch later.
