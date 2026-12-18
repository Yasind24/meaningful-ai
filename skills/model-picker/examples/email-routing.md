# Example: which model should route customer emails?

The models, results and prices here are made up to show the method. Run your own bake-off with real prices before deciding anything.

**Task:** an energy retailer receives 20,000 customer emails a day. Route each to one of six queues (billing, moving home, outage, meter fault, complaint, other).

**Bar:** at least 85% correct, agreed with the contact-centre lead, since a human fixes misroutes. **Latency:** p95 under 3 seconds, so routing keeps up during storms.

**Test set:** 60 real emails (anonymised), including 15 hard ones: two issues in one email, Tamil and English mixed, angry one-liners.

**Candidates:** `large-model`, `medium-model`, `small-model`. Inputs: [results](email-routing-results.jsonl), [prices](prices-illustrative.json).

```
$ python scripts/pick.py examples/email-routing-results.jsonl examples/prices-illustrative.json \
    --requests-per-day 20000 --bar 0.85 --p95-ms 3000
prices as of ILLUSTRATIVE; bar 85%
model                         pass        95% CI   p95 ms    per month  status
medium-model               57/60         86%-98%     1517      990 USD  ok
small-model                48/60         68%-88%      637      240 USD  pass rate could be as low as 68% (bar 85%)
large-model                58/60         89%-99%     3481    5,498 USD  p95 latency 3481 ms over 3000 ms

pick: medium-model
  statistically indistinguishable from large-model (97%), saving 4,508 USD/month
```

## Report

**Pick: `medium-model`.** 57 of 60 correct (95% interval 86% to 98%), p95 1.5 seconds, about 990 USD a month at 20,000 emails a day.

**Trade-off:** `large-model` got one more email right, which this test set cannot tell apart from luck, costs about 4,500 USD a month more, and misses the latency limit. `small-model` is four times cheaper but could be as low as 68% correct; it failed most of the mixed-language emails.

**Worth trying next:** give `small-model` five example emails in the prompt and re-run. If its interval clears 85%, it saves another 750 USD a month.

**Re-test when:** a provider changes prices or ships a new model, or the queue list changes.

**Prices as of:** illustrative only.
