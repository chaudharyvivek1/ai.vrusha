# Stage 2 — the training pairs, and the ceiling that decides whether they are worth it

**Wave 158 · `vrusha/eval_sets/pairs.py`, `tests/test_pairs.py`**

## Why pairs, not answers

A cross-encoder does not need answer labels. **It needs rankings**, and the negatives are free —
they are whatever retrieval already returned and got wrong.

```python
{"question": ..., "positive": <the passage that contains the fact>,
 "negatives": [<passages retrieval returned that do not>], "label": 1}
```

## The measurement that matters more than the file

**Before any training: how often is the positive inside retrieval's window?** That is the **ceiling**
a cross-encoder trained on these pairs could reach. Training can only rank what retrieval delivered.

| set | questions | pairs | **ceiling** | negatives/question | **training rows** |
|---|---|---|---|---|---|
| **prose_facts** (1,259) | 1,259 | **1,256** | **0.998** | 19.0 | **23,864** |
| **identifiers** (400) | 400 | **200** | **0.500** | 19.0 | 3,800 |

**23,864 rows exist. `PLAN-TRAIN.md` estimated ~30,000. The estimate was close.**

## The ceiling is the finding, and it cuts both ways

**The prose set's ceiling is 0.998** — retrieval almost always puts the right document in the top
20. **That sounds excellent and it is a problem:**

> **A set where the positive is always in the window has no hard negatives.** A cross-encoder
> trained on it learns to separate the right passage from passages that were never close, which is
> the easy part.

**The identifier set's ceiling is 0.500** — for half its questions the positive is not in the window
at all, so those questions cannot train anything. **The half that can, though, are genuinely hard.**

| | prose | identifiers |
|---|---|---|
| ceiling | **0.998** | **0.500** |
| negatives are | easy | **hard** |
| trains a selector on | little | **the actual failure** |

**The recommendation changes:** train on the **identifier** set's 3,800 hard rows first, not the
prose set's 23,864 easy ones. **Volume is not the same as difficulty.**

## Why the prose ceiling is so high

**38 documents, window of 20.** The candidate window covers most of the corpus, so the right document
is almost always in it. **This is a corpus-size artefact, not a retrieval achievement** — at 10⁵
chunks the ceiling would be far lower.

**A test asserts the ceiling stays within [0, 1] and that pairs + misses = questions**, so a future
corpus change cannot silently produce a meaningless ceiling.

## What this does not do

| limitation | why |
|---|---|
| train anything | this builds the file; training is Stage 3 |
| filter negatives by difficulty | all retrieved non-positives are used, hard or easy |
| deduplicate near-identical negatives | chunk overlap means some are near-duplicates |
| use human labels | none exist; the `fact` is the proxy |

**The third row is a real defect**: adjacent chunks from one document are near-duplicates, and a
cross-encoder can score them all highly. **A difficulty filter is the next refinement**, and this
wave does not claim to have one.

## Checklist

- [x] **pairs built with free negatives** from retrieval (tested)
- [x] **the ceiling measured before training**: 0.998 prose, 0.500 identifiers (tested)
- [x] **23,864 training rows** — within 20% of the plan's estimate
- [x] a question with no positive is **counted, not silently dropped** (tested)
- [x] **the high ceiling named as a warning**, not a success
- [x] the recommendation changed: **train on the hard 3,800 rows, not the easy 23,864**
- [x] **the near-duplicate negative defect stated**, with the filter it needs
