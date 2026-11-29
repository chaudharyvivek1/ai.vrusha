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

## Wave 124: where the answer is lost

| metric | value |
|---|---|
| **ceiling** -- the answer present in a retrieved chunk | **0.675** (27/40) |
| accuracy | 0.250 (10/40) |
| **selection loss** | **0.63** |

**Selection throws away 63% of the answers retrieval made available.** Without the ceiling, a
selection failure and a retrieval failure are **indistinguishable** -- both show up as "the
answer is wrong".

**The mechanism:** `compose_answer` scores sentences by **term overlap with the question**, and
the question and the answer rarely share terms. "How do I stop the crawler from hammering a
site" expects *rate, limit*; the word **hammering** appears nowhere in the answer passage, so
that sentence scores zero and is never selected.

**This is wave 119's finding again, in a different layer** -- there the extractor could not see
a name without capitalisation; here the selector cannot see an answer without a shared word.
**Both are lexical matching standing in for meaning.**

## What this does not measure

Human-judged answers (needs labels) - why the wrong passage was chosen (a separate
investigation) - the fix - generative answers (`ask` is extractive).
