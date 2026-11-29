# V4 Part 49 — what `ask` says, measured for the first time

**Wave 123 · `vrusha/evaluate.py`, `bench/registry.py`, `tests/test_answer_eval.py`**

## The gap

Every measurement in this project scored **retrieval** — recall@5, nDCG, MRR, FTS5 against
vectors. **The product's output is the answer**, and it had never been scored.

A pipeline can find the right passage and still answer the wrong thing. Nothing measured
that, so nothing knew.

## The numbers

| | |
|---|---|
| questions | 40 |
| answered (not refused) | **40 / 40** |
| **answered correctly** | **10 / 40 = 0.250** |
| **cited the right document** | **26 / 40 = 0.650** |
| **accuracy given the evidence** | **0.385** |

## What the three numbers say together

```
retrieval delivers the right document   0.650
the answer is correct                   0.250
```

**The answer layer loses 62% of what retrieval delivered.** Of the 26 questions where the
right document was cited, **only 10 produced a correct answer**.

**Retrieval is not the weak link. The answer layer is** — and it was the one layer nobody had
measured, because retrieval is the part that is interesting to measure.

## The failures, and they are real

```
Q: how do I stop the crawler from hammering a site        (rate, limit)
A: "No crawler that follows everything. Depth, page count and domain are capped…"
```

**The question asks about rate limiting. The answer quotes the crawling-scope passage.**
Both passages exist; the wrong one was chosen. That is a **selection** failure, not an
extraction one.

```
Q: why are my results wrong after I added new pages      (stale, rebuild)
A: "It looked wrong — the useful signal for choosing a canonical name is how often it occurs…"
```

**The answer is about entity canonicalisation.** The question is about stale results.

## Why 0.250 is a floor, not the truth

**The check is a keyword match, and it is weak** — it proves the answer *mentions* the right
thing, not that it is right. Three ways it understates:

| understated by | example |
|---|---|
| a paraphrase | the answer says "throttling" where the keyword is "rate limit" |
| a correct short answer | "Yes, on CPU." does not contain "model" |
| a synonym | "rebuild" vs "reindex" |

**And one way it overstates:** an answer that lists every keyword in a wrong sentence
passes. The real number is **not 0.250**, and it is **not knowable without human labels**.

**What is knowable is the shape:** retrieval 0.65 → answers 0.25 is a **large, consistent
loss**, and no paraphrase explains a gap that size across 16 questions.

## What this does not do

| limitation | why |
|---|---|
| human-judged answers | needs labels this sandbox cannot produce |
| why the wrong passage was chosen | a separate investigation; this wave measures |
| the fix | selection needs scoring across passages, which is a design decision |
| generative answers | `ask` is extractive, and the extractive path is what was measured |

## Checklist

- [x] **the answer scored for the first time** — accuracy 0.250 (tested)
- [x] **the citation rate reported separately** — 0.650 (tested)
- [x] **the conditional `accuracy_given_evidence`** — 0.385 (tested) — the number that
      separates retrieval loss from answer loss
- [x] an unanswerable question is not scored correct (tested)
- [x] **the weakness of a keyword check declared in the docstring** (tested)
- [x] both failure modes shown with real output
- [x] the ways the number understates and overstates, listed
