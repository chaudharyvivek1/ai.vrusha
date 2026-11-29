# What `ask` says

**Benchmark:** `answers` · **measures:** the answer, not the retrieval · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| questions | 40 |
| answered (not refused) | **40** |
| **correct** | **10** |
| `accuracy` | **0.250** |
| `citation_rate` | **0.650** |
| `accuracy_given_evidence` | **0.385** |

## What they say together

```
retrieval delivers the right document   0.650
the answer is correct                   0.250
```

**The answer layer loses 62% of what retrieval delivered.** Of the 26 questions where the
right document was cited, **only 10 produced a correct answer**.

**Retrieval is not the weak link. The answer layer is** -- and it was the one layer nobody had
measured.

## The failures

```
Q: how do I stop the crawler from hammering a site   (rate, limit)
A: "No crawler that follows everything. Depth, page count and domain are capped..."

Q: why are my results wrong after I added new pages  (stale, rebuild)
A: "It looked wrong -- the useful signal for choosing a canonical name is how often it occurs..."
```

The question asks about rate limiting; the answer quotes the **crawling-scope** passage. Both
exist; the wrong one was chosen. **A selection failure, not an extraction one.**

## Why 0.250 is a floor

The check is a **keyword match**: it proves the answer *mentions* the right thing, not that it
is right. It understates on a paraphrase ("throttling" for "rate limit"), a correct short
answer ("Yes, on CPU."), and a synonym ("reindex" for "rebuild"). It overstates when an answer
lists every keyword in a wrong sentence.

**The real number is not 0.250, and it is not knowable without human labels.** What is knowable
is the shape: **0.65 -> 0.25 is a loss no paraphrase explains across 16 questions.**

## What this does not measure

Human-judged answers (needs labels) - why the wrong passage was chosen (a separate
investigation) - the fix - generative answers (`ask` is extractive).
