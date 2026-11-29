# V4 Part 50 — where the answer is lost

**Wave 124 · `vrusha/evaluate.py`, `bench/registry.py`, `tests/test_answer_eval.py`**

Part 49 found **accuracy 0.250** and asked where the answers went. This part answers it with
one number.

## The ceiling and the loss

| | |
|---|---|
| questions | 40 |
| **the answer was present in a retrieved chunk** | **27 / 40 = 0.675** |
| the answer came out | **10 / 40 = 0.250** |
| **selection loss** | **0.63** |

**Selection throws away 63% of the answers retrieval made available.** Seventeen questions had
the material in hand and produced nothing usable from it.

## Why this number is the one that matters

Without it, a selection failure and a retrieval failure are **indistinguishable** — both show
up as "the answer is wrong". With it, the two separate:

```
retrieval ceiling   0.675   <- the material is there
answer accuracy     0.250   <- it is not used
```

**And it rules out the obvious fix.** Improving retrieval would move the ceiling, not the
accuracy: at 0.675 the ceiling is already nearly seven questions in ten, and the pipeline
converts only four in ten of those.

## The mechanism, and it is the same one twice

`compose_answer` scores sentences by **term overlap with the question**:

```python
question_terms = _terms(question)
score = _score(sentence, question_terms)
```

**The question and the answer rarely share terms.**

```
Q: how do I stop the crawler from hammering a site     (rate, limit)
```

The question says **hammering**. The answer says **rate limit**. The overlap is zero, so the
sentence containing the answer **scores zero and is never selected** — while a sentence that
happens to repeat "crawler" wins.

**This is wave 119's finding again, in a different layer.** There the extractor could not see
a name without capitalisation; here the selector cannot see an answer without a shared word.
**Both are lexical matching standing in for meaning.**

## The experiment that did not ship

A **rank prior** — prefer sentences from earlier hits, since retrieval already judged them
relevant:

```python
score = _score(sentence, question_terms) + weight / hit_index
```

| weight | accuracy (in the experiment harness) |
|---|---|
| 0.0 | 0.125 |
| 0.3 | 0.200 |
| 1.0 | 0.175 |
| **3.0** | **0.225** |

**It helps, and it is not shipped.** The harness numbers are not the pipeline's — my
reimplementation scored 0.125 where the real pipeline scores 0.250, because it lacks the
dedup, the character budget and the citation pass. **A weight tuned against a harness that
does not match the pipeline is a number, not an improvement.**

**It is recorded because it is the cheapest next step, and because a negative-looking
experiment that points somewhere is worth more than a guess.**

## What this does not do

| limitation | why |
|---|---|
| fix the selection | needs a scorer that does not depend on shared words — an embedder over sentences, which costs latency |
| human-judged answers | still needs labels |
| tune the rank prior properly | needs the harness to match the pipeline first |
| explain the 13 unreachable questions | that is the retrieval ceiling, measured elsewhere |

## Checklist

- [x] **the ceiling measured** — 0.675 (tested)
- [x] **selection loss** — 0.63 (tested)
- [x] the two failures separated for the first time
- [x] the mechanism named: question terms vs answer terms do not overlap
- [x] **the rank-prior experiment recorded, with the reason it did not ship**
- [x] the link to wave 119's casing limit — the same root cause in a second layer
- [x] what would actually fix it, and its cost
