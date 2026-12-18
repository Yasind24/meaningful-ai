---
name: model-picker
description: Choose the cheapest AI model that is good enough for a specific task, by agreeing a quality bar, running a small bake-off of candidate models on real test cases, and comparing pass rates (with uncertainty), latency and monthly cost from current prices. Use whenever someone asks which LLM or model to use, whether a cheaper or smaller model would do, how much an AI feature will cost to run, or wants to compare models for a use case, even if they do not say "pick".
---

# Model picker

Teams usually pick a model by reputation: the biggest one for anything important, whatever the last blog post praised for everything else. That often means paying many times more than needed for a task a smaller model does just as well, or shipping a cheap model nobody tested.

This skill makes the choice with evidence. Agree what "good enough" means, test a few candidates on cases from the real task, and pick the cheapest one that clears the bar, with honest error bars.

The person sets the bar and owns the trade-off between quality, speed and cost. You measure.

## Files

- `scripts/pick.py`: reads bake-off results and a price sheet, then reports pass rate with a 95% interval, p95 latency and monthly cost per model, and picks the cheapest that clears the bar. Standard library only.
- `assets/prices-template.json`: the price sheet shape. Fill it from the providers' pricing pages and record the date.
- `references/bake-off.md`: how to build test cases, grade them, and avoid the usual traps.
- `examples/email-routing.md`: a full run with made-up models and prices.

## Step 1: Define the task and the bar

Get, or propose and confirm:
- **The task** in one sentence, with its inputs and outputs.
- **The bar:** the pass rate below which the feature is not worth shipping, agreed with whoever owns the outcome. Also any latency limit (p95) and any hard constraints: data residency, on-premises, open weights, context length, a provider the company already contracts with.
- **Volume:** requests per day, now and in a year.

## Step 2: Get current prices

Prices and model line-ups change every few months, so never use remembered numbers. Look them up on each provider's official pricing page (search the web), copy them into a price sheet with the date and the source URLs, and note any batch, caching or committed-use discounts that apply to this workload.

## Step 3: Build the test set and shortlist

- 30 or more test cases drawn from real inputs, including the hard and ugly ones (see `references/bake-off.md`). With fewer, the interval is too wide to tell models apart.
- A grading rule per case that someone other than you would agree with: exact match, a checker script, or a rubric. If an LLM judge grades, audit it first (the metric-audit skill does this).
- Three or four candidates spanning price tiers: one large, one mid, one small or open-weight. Always include the cheapest model that plausibly could work.

## Step 4: Run the bake-off

Run every case on every candidate with the same prompt, and record one JSON line per run: `model`, `case`, `pass`, `input_tokens`, `output_tokens`, `latency_ms`. Use the token counts the API reports, not estimates. Then:

```bash
python <skill-dir>/scripts/pick.py results.jsonl prices.json --requests-per-day 20000 --bar 0.9 --p95-ms 3000
```

A model qualifies when the low end of its 95% interval clears the bar, so a lucky streak on a few cases does not win. Exit code 2 means nothing qualified.

## Step 5: Report

1. **Pick** and the one-line reason, with its pass rate, interval, p95 latency and monthly cost.
2. **The table** from the script.
3. **The trade-off:** what the next better model would add and what it would cost per month. If their intervals overlap, say the difference is not measurable with this test set.
4. **If nothing qualified:** what to try before paying for a bigger model (better prompt, examples, retrieval, splitting the task) and whether the bar is realistic.
5. **Re-test trigger:** re-run the bake-off when prices change, a new model ships, or the inputs change. Keep `results.jsonl` and the test set for that.
6. **Prices as of** the date and source.

## Boundaries

- Do not recommend from memory or leaderboards alone. Public benchmarks are a reason to shortlist a model, never to pick it.
- Do not send confidential test data to a provider the person has not approved.
- A bake-off measures this prompt on these cases. Say so, and do not generalise to other tasks.
