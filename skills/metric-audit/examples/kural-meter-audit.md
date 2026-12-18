# Example: auditing a poetry meter score

This is a real audit from kural-gpt, a tiny GPT built from scratch trained to write Thirukkural couplets. The numbers are from its December 2026 runs.

## Claim

"A high meter score means the model writes new couplets in correct Kural form (4 + 3 words, venba meter)."

## Probes

| Group | n | What | Meter pass rate |
| --- | --- | --- | --- |
| `real` | 1330 | Real kurals | 89.3% |
| `random` | 1000 | Random 4 + 3 word salads from real kural words | 6.8% |
| model | 100 | Fine-tuned model outputs (run 2) | 83% |

## What fooled it

The fine-tuned model scored 83%, close to real kurals. The copy check told a different story:

```
$ python scripts/audit.py copies run2_outputs.txt train_kurals.txt --n 4
outputs: 100
exact copies: 79 (79%)
```

79 of 100 outputs were word-for-word training kurals, and none were held-out ones. The checkpoint was also chosen by meter score, so the selection step itself rewarded memorisation.

A second probe set found the meter checker accepted 55.8% of deliberately broken venbas (`near_miss`), so even non-copied passes were weak evidence.

## Verdict

**Misleading.** Copying training data scores like real work, and half of near-misses pass the checker.

## Guards added, before and after

1. Score copies as zero, and select checkpoints on that copy-penalised score.
2. Replace the loose checker with a strict one (adds linking rules between feet). Strict checker: 98.3% of real kurals pass, 0% of fakes.

| | Before | After |
| --- | --- | --- |
| Headline meter score | 83% | 15% (strict) |
| Exact copies | 79% | 5% |
| New and in correct form | 9 / 100 | 21 / 100 (loose checker) |

The honest number is lower and much more useful: it measures the thing the project is actually about.

## Not tested

Whether the strict checker agrees with a Tamil scholar on borderline poems. That needs human ratings.
