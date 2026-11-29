# V4 Part 60 — measure the density before building the signal

**Wave 134 · `vrusha/eval_sets/density.py`, `tests/test_density.py`**

## The rule this serves

Wave 59 produced it from three measurements:

> **A bonus helps when it fires on a minority of candidates. It does nothing when it fires on all
> of them, and it does nothing when it fires on none.**

| signal | fires on | effect |
|---|---|---|
| identifier, on documentation | 45% | **works** (p < 0.0001) |
| identifier, on Wikipedia | 0.1% | inert |
| prose facts, on Wikipedia | 92.7% | inert |

**So the next signal must be chosen by density — and density costs one pass over the corpus.**
This wave does that pass instead of writing another bonus and finding out afterwards.

## The table

| signal | wiki-companies | bbc-news | docs |
|---|---|---|---|
| first_sentence | 1.5% | 0.4% | 2.4% |
| **has_year** | **49.9%** ✅ | 3.2% | 1.1% |
| has_percentage | 0.8% | 0.0% | 0.0% |
| has_superlative | 10.8% | 8.1% | 7.3% |
| has_quote | 2.8% | 0.0% | 8.9% |
| **has_rare_proper_noun** | 74.5% | 0.0% | **34.5%** ✅ |
| has_number_and_unit | 12.7% | 0.7% | 0.3% |

**Two candidates land in the 20–70% band**, and both are worth a wave.

## The falsifiable prediction

**`has_year` fires on 49.9% of Wikipedia sentences — almost exactly the identifier signal's 45%
on documentation, which worked.**

**So the rule predicts: a year bonus should produce a significant effect on the Wikipedia corpus.**

**That prediction is written down before the test**, which is the difference between this series
and the eight parts before wave 53. If the year bonus does *not* work at 49.9%, **the rule is
wrong** and the density is not what makes a signal rank.

**Either outcome is a result, and this wave commits to both.**

## The bug this wave found, and it is the lesson again

**`first_sentence` read 0.0% on every corpus.** The `index` counted across the whole flattened
sentence list, so only the very first sentence of the first document scored.

**A density of zero is exactly what the rule predicts for a dead signal** — so the number looked
like a *finding* ("sentence position is useless") when it was a **bug**.

**Fixed by making the index per document**, and the corrected value is 1.5% — which is what
1 sentence in ~70 should be.

**A prediction that explains a zero is dangerous**, because it makes the bug look like
confirmation. That is the third time in this programme a measurement broke at its first element
(waves 106, 107, 109).

## What this does not do

| limitation | why |
|---|---|
| prove density is the *only* thing that matters | it is the only thing measured so far |
| test `has_year` | that is the next wave; this one only predicts it |
| measure a question-dependent signal | every signal here is sentence-level |
| pick between the two usable candidates | both are worth testing; `has_year` first because the prediction is sharper |

## Checklist

- [x] **seven candidate signals measured on three corpora** (tested)
- [x] **two land in the band**: `has_year` 49.9%, `has_rare_proper_noun` 34.5% (tested)
- [x] a percentage is too rare everywhere, and the rule says so (tested)
- [x] **the prediction stated before the test**: a year bonus should work at 49.9%
- [x] **both outcomes committed to** — if it fails, the rule is wrong
- [x] the `first_sentence` bug found and recorded — **a zero that looked like a finding**
