---
name: data-readiness
description: Check whether a table, CSV export, database extract or folder of documents is actually ready to feed an AI, ML or RAG system, by profiling it for gaps, duplicates, broken keys, label problems, staleness and personal data, and turning that into a red, amber or green verdict with fixes and owners. Use whenever someone asks "is our data ready for AI", wants to train a model or build a chatbot over company data, shares a dataset before modelling, or plans a RAG or knowledge assistant over documents, even if they do not say "readiness".
---

# Data readiness

The model is rarely the reason an enterprise AI project slips. The data is: the customer ID that is not unique, the label that exists for 3% of rows, the "latest" extract that is a year old, the shared drive where a third of the files are copies, the email addresses nobody noticed were in the training set.

This skill finds those problems before anyone builds on top of them, and turns them into a short list of fixes with owners. It reads the data locally and never sends it anywhere.

The person decides what the data is for. You say whether it is fit for that purpose and what it would take to make it fit.

## Files

- `scripts/profile_data.py`: profiles a CSV (`table`) or a folder of documents (`docs`) and rates each check GREEN, AMBER or RED with the number behind it. Standard library only.
- `references/checks.md`: what each check means, the thresholds, and the questions only a human can answer (ownership, consent, lineage).
- `examples/meter_customers.csv` and `examples/meter-readiness.md`: a churn-model dataset with planted problems, profiled and written up.

## Step 1: Name the purpose

Readiness only means something against a purpose. Get one sentence: "We want to use this data to ___." The purpose decides which checks matter:

- **Prediction or classification** (churn, failure, fraud): needs a target column, enough history, a unique key, and a label that is not too rare.
- **Analytics or forecasting**: needs time coverage, freshness and consistent units.
- **RAG or a knowledge assistant over documents**: needs current, de-duplicated, extractable text, and no personal data the users should not see.

Also ask who owns the data and whether it may be used for this purpose. The script cannot answer that, and it is the most common blocker.

## Step 2: Profile

Work on a copy or an extract, never the live system. Large tables: a sample of 100,000 rows is enough for most checks, but say it was a sample.

```bash
python <skill-dir>/scripts/profile_data.py table data.csv --key customer_id --target churned --time bill_month
python <skill-dir>/scripts/profile_data.py docs ./policies/
```

Add `--json` for machine-readable output and `--as-of YYYY-MM-DD` to measure freshness from a fixed date.

## Step 3: Look at real rows

Numbers hide things. Open 10 random rows (or 5 random documents) and check: do values mean what the column name says, are units consistent, are there placeholder values (`9999`, `TBD`, `1900-01-01`) that the profiler counted as real? Add anything you find to the report.

## Step 4: Report

Short, in this shape:

1. **Purpose:** the sentence from Step 1.
2. **Verdict:** **Ready**, **Ready with fixes**, or **Not ready**. Not ready means at least one RED check that blocks the purpose, or no confirmed right to use the data.
3. **Blockers:** each RED check, why it matters for this purpose, the fix, and who would own the fix (data owner, source system team, privacy officer, the business).
4. **Fixes to plan:** each AMBER check, in one line.
5. **What looked fine:** one line, so people know what was checked.
6. **Not checked:** consent, lineage, meaning of columns, anything outside the sample.

A RED check does not always block. Personal data is RED by default, but it may be fine if the purpose allows it and access is controlled; say what decision is needed and from whom.

## Boundaries

- Never paste rows containing personal data into the report. Quote column names and counts, not values.
- Do not clean or "fix" the person's data unless asked. Recommend; they decide.
- The PII scan finds common patterns (emails, phone numbers, card numbers, IPs, obvious column names). It will miss names in free text and national ID formats it does not know. Say so.
