# Example: triaging three utility AI ideas

Input: [utility-use-cases.json](utility-use-cases.json). These are illustrative use cases with made-up evidence, not a real client's.

```
$ python scripts/triage.py examples/utility-use-cases.json --md
```

| # | Use case | Verdict | Total | Weakest | Assumed | Next step |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bill-shock explainer for customer service | Build | 19/25 | adoption | - | sit with three future users and test the workflow on paper |
| 2 | Transformer failure prediction | Fix first | 17/25 | data | adoption | have the data owner pull a real sample and check coverage, quality and history |
| 3 | AI chatbot for outage status | Not AI | | - | - | gate 'needs_ai' failed: a simpler non-AI approach would get most of the value |

## Bill-shock explainer: Build

The least glamorous idea wins. The data already lives in one warehouse with an owner, a human checks every draft, and the outcome (handle time) is the metric the contact centre is run on. **Weakest link:** adoption is only 3, so test the drafting workflow with three agents on paper before building screens. **Next step:** contact-centre lead runs a one-week paper test with 30 real high-bill calls.

## Transformer failure prediction: Fix first

The most valuable idea on the list, and the one the room will push for. But failure history lives in free-text work orders across two systems, and a third of them have no asset ID, so a model would learn from guesses. **Weakest link:** data. **Next step:** the asset data owner pulls six months of work orders and measures how many can be linked to a transformer, two weeks. If it is above about 80%, re-score; it likely becomes a Pilot. **Assumed:** adoption by planners; nobody has asked them yet.

## Outage status chatbot: Not AI

The outage management system already knows which areas are out and the restore estimate. A postcode lookup page and SMS alerts deliver that answer faster, cheaper and without a model that might make up a restore time on a storm night. Spend the money on the alerts.
