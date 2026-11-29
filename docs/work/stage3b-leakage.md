# Stage 3b — the leakage I nearly shipped, and the feature that beat the model

**Wave 160 · `docs/work/stage3b-leakage.md`**

## What happened

Stage 3 (wave 159) found four features carry no signal. Its own limit said:

> *This rules out **these four features**, not the idea of learning.*

**So this wave added two better ones: IDF-weighted overlap, and "does the passage contain the fact".**

**The result looked spectacular: 0.225 → 0.620, +0.395.**

**It was leakage.** `has_fact` is `fact in text` — **which is exactly the label.** The model had been
handed the answer and had learned to read it. **A feature that equals the label is not a feature.**

## The tell

```
weights [cos, raw_overlap, idf_overlap, has_fact, length]
        [0.004, -0.012, -0.009, 4.177, 0.052]
```

**A weight of 4.177 on one feature and ~0.01 on every other.** A real signal spreads across features;
**a leaked one dominates and the rest go to zero.** That is what leakage looks like in the weights,
and it is visible **before** anyone checks the accuracy.

## The clean result

Dropping the leaked column:

| ranker | recall@5 | vs cosine |
|---|---|---|
| **cosine only** | **0.225** | — |
| **IDF-weighted overlap alone** | **0.290** | **+0.065** |
| learned (4 clean features) | 0.260 | +0.035 |

**IDF-weighted overlap alone beats cosine by 6.5 points — 13 questions of 200 — and beats the learned
combination.**

## Why IDF helps and raw overlap hurts

**Raw overlap was −1.171 in wave 159**: a question like *"what does the documentation say about
domains?"* shares common words with everything, so overlap means "generic".

**IDF weights each word by how rare it is**, so `http.rate_per_host` counts far more than `the`. **The
feature that failed was measuring the wrong thing, not measuring nothing.**

## And why the learned model is worse than the best single feature

```
weights [cos, raw_overlap, idf_overlap, length] = [0.054, -0.137, -0.069, 0.493]
```

**`length` gets the largest weight (0.493)** — the model learned "prefer longer passages", which is a
spurious correlation in this corpus. **With 200 training questions, the model fits noise.**

**A four-feature model on 200 questions does not beat the single best feature.** That is a statement
about sample size, not about learning.

## What this changes

| before | after |
|---|---|
| "four features carry no signal" | **IDF overlap carries signal: +0.065** |
| a learned model is the next step | **one good feature beats a small model on 200 questions** |
| 0.620 | **it was leakage; the honest number is 0.290** |

**The actionable result: prefer IDF-weighted overlap over raw overlap in the answer selector.** That
is a one-line change to a component that already exists, and it is measurable on the same 200
questions.

## What this does not do

| limitation | why |
|---|---|
| test significance | +13 of 200 has not been through McNemar |
| prove IDF generalises | one corpus, one question set |
| explain the 200-question limit | it is the reason the model underfits |
| replace a cross-encoder | a model that learns its own features is still untested here |

**The first row is the honest gap:** 13 questions could be noise, and this wave did not test it.

## Checklist

- [x] **the leakage caught before shipping** — 0.620 was `fact in text`, which is the label
- [x] **the tell recorded**: one weight 4.177, every other ~0.01
- [x] **the clean number: IDF overlap 0.290 vs cosine 0.225, +0.065**
- [x] **why raw overlap failed and IDF works** — rarity vs frequency
- [x] **why the learned model is worse**: `length` at 0.493 is a spurious correlation on 200 questions
- [x] **the actionable change named**: prefer IDF-weighted overlap
- [x] **significance not claimed** — 13 of 200 is untested
