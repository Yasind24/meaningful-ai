# Example: is this billing extract ready for a churn model?

Input: [meter_customers.csv](meter_customers.csv), a synthetic extract of 402 rows from an energy retailer's billing system, with problems planted on purpose.

```
$ python scripts/profile_data.py table examples/meter_customers.csv \
    --key customer_id --target churned --time bill_month --as-of 2026-12-18
[AMBER] rows: 402 rows
[GREEN] duplicate rows: 2 exact duplicate rows (0.5%)
[RED  ] missing values: worst column 'contact_email' is 67% empty
[AMBER] constant columns: country holds a single value
[RED  ] personal data: contact_email: email
[AMBER] key 'customer_id': 4 duplicate and 0 empty keys
[AMBER] target 'churned': 2 classes, 100 rows unlabelled (25%); smallest class 3.3% (always-majority baseline 97%)
[RED  ] time 'bill_month': 2024-01-01 to 2025-12-01 (700 days of history, newest is 382 days old; 402/402 parseable)

overall: RED
```

## Report

**Purpose:** predict which customers will leave in the next three months, so retention offers go to the right people.

**Verdict: Not ready.** Two blockers, both fixable.

**Blockers**

1. **The extract is a year old.** The newest bill is December 2025. Tariffs and prices have changed since, so a model trained on this would describe last year's customers. *Fix:* pull a fresh extract through last month. *Owner:* billing data team.
2. **Email addresses are in the data.** A churn model does not need them. *Fix:* drop `contact_email` from the modelling extract. *Owner:* whoever builds the extract; confirm with the privacy officer. Dropping it also removes the 67%-empty column.

**Fixes to plan**

- Churn is rare (3.3% of labelled rows), so a model that always says "stays" scores 97% accuracy. Measure with recall on churners and precision of the top decile, not accuracy.
- A quarter of rows have no churn label. Find out why before training: are they new customers, or a definition gap?
- `customer_id` repeats for 4 rows. Check whether these are real duplicates or one ID reused across accounts.
- 402 rows is enough for a first look, not a model. The real extract should be all customers.
- `country` is always IN: fine, but drop it.

**What looked fine:** dates parse cleanly, `kwh` is numeric throughout, exact duplicate rows are under 1%.

**Not checked:** how "churned" is defined and who sets it, whether customers consented to this use, whether the extract is filtered.
