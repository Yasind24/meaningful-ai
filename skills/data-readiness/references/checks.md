# Checks and thresholds

## Table checks (`profile_data.py table`)

| Check | GREEN | AMBER | RED | Why it matters |
| --- | --- | --- | --- | --- |
| rows | 1,000+ | 101 to 1,000 | 100 or fewer | Too few rows and any model just memorises. |
| duplicate rows | under 1% | 1% to 5% | 5%+ | Duplicates leak between train and test and inflate scores. |
| missing values (worst column) | under 20% | 20% to 50% | 50%+ | A mostly empty column is noise, or a sign the field is optional upstream. |
| constant columns | none | any | | Carries no information; often a filter applied at extract time. |
| personal data | none found | | any found | Needs a decision on purpose, access and minimisation before use. |
| key | under 0.1% bad | 0.1% to 1% | 1%+ | A non-unique key breaks joins and double-counts customers. |
| target | labelled 90%+, smallest class 5%+ | some unlabelled or smallest class 1% to 5% | half unlabelled, smallest class under 1%, or one class | Rare labels need a different approach; one class cannot be learned. |
| time | 365+ days of history, newest within 7 days | under a year or newest within 90 days | under 90 days of history or newest over 90 days old | Old data describes a world that has moved on. Short history misses seasons. |

Thresholds are starting points. A fraud model lives with a 0.1% minority class; a weekly forecast needs data newer than 7 days. Adjust and say so.

## Document checks (`profile_data.py docs`)

| Check | Meaning |
| --- | --- |
| files | Under 5 is RED, under 50 AMBER: too little to justify retrieval. |
| formats needing extraction | PDF, Word, PowerPoint and scans need text extraction (and OCR for scans) before anything else. Quality varies a lot; test it. |
| duplicates | Exact duplicate text. Near-duplicates (v1, v2, final, final-final) are not caught; look at file names too. |
| empty or near-empty | Usually failed exports or placeholders. |
| personal data | Any match is RED: a RAG system will happily quote it to anyone with access. |
| staleness | Share of files last modified over two years ago. File dates are a rough proxy; a policy can be old and still current, or new and superseded. |

## Questions only a human can answer

Ask these every time. Any "don't know" goes in the report under Not checked.

1. **Ownership:** who owns this data and fixes it when it breaks?
2. **Right to use:** was it collected for a purpose that covers this one? Does a contract, consent or regulation limit it?
3. **Lineage:** which system does it come from, and is this extract complete or filtered?
4. **Meaning:** what does each column really mean, and has the definition changed over time (for example, a new churn definition in 2024)?
5. **Ground truth:** for a target column, who decided the label and how reliable is that decision?
6. **Access:** who will be able to see model outputs, and should they be able to see the underlying data?
