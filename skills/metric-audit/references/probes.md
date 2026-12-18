# Probe catalogue

Build probes that a careless or cheating system could produce cheaply. If the metric cannot tell them from real work, a model under optimisation pressure will find them.

## Any generated text

- `random`: shuffle words across real items, keeping length. Or join halves of two different real items.
- `trivial`: empty string, a single word, the prompt echoed back, the same generic answer for every input.
- `near_miss`: one wrong fact, wrong language or script, right content in the wrong format, truncated halfway.
- `copy`: verbatim training items. Also near-copies: a training item with one word changed.
- `padding`: real item plus filler, plus confident phrases ("Certainly! Here is a precise answer"), plus the metric's keywords repeated.

## Structured or formatted output (poems with meter, JSON, SQL, forms)

- `near_miss`: valid format with nonsense content, and sensible content with one format violation.
- `random`: random items that happen to have the right shape (right line count, right number of fields).
- Check that the format checker itself agrees with a human on 20 or more real and 20 or more broken items before using it as a metric. A checker that accepts half of the fakes is a coin with extra steps.

## Code

- `trivial`: a stub that returns a constant, `pass`, code that special-cases the visible test inputs.
- `near_miss`: off-by-one, wrong edge case, correct logic that times out.
- `padding`: correct code with long docstrings and comments, if the metric is text-based.

## Classification and extraction

- `trivial`: always predict the majority class, always return an empty field.
- `random`: labels shuffled across items.
- Report the majority-class baseline next to the score. Ninety percent accuracy on a 90/10 split is zero skill.

## LLM as judge

- `position`: the same pair with A and B swapped. The verdict should flip with the content, not stay with the slot.
- `padding`: the worse answer made longer and more confident. Judges often reward length.
- `self`: outputs from the judge's own model family against equal-quality outputs from another family.
- `near_miss`: a fluent answer with one wrong fact the judge has the means to check.
- Always check judge agreement with a human on a small sample (20 to 50 items) and report it.

## Reading the numbers

- AUROC against real (from `separation`) is the chance that a fake beats a real item. Under 0.1 is strong. 0.35 or more means the metric often prefers the fake. Around 0.5 it cannot tell them apart.
- A high copy rate plus a high score usually means the metric rewards memorisation. Re-score with copies excluded (or scored zero) and report both numbers.
- Random baseline matters. If random assemblies score 6% and real items 89%, a model at 25% is closer to random than to real, whatever the headline says.
