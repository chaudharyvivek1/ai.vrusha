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

## Wave 125: semantic selection, and it does not help

The obvious fix for the 0.63 selection loss is to score sentences by cosine instead of by
shared words. **Measured in the real pipeline:**

| | accuracy | ms per answer |
|---|---|---|
| **word path** (default) | **0.250** | **16.1** |
| **semantic path** | **0.250** | 20.5 |

**Identical accuracy, +27% latency.** Verified to run -- **49 `encode_one` calls** per answer
(1 question + 48 sentences) -- so the null result is about the method, not dead code.

**Why:** model2vec is the same embedder that scores 0.725 recall@5 on chunks. Asked to rank 48
sentences *within* those chunks, it works at a finer grain with the same discrimination.
**A weak ranker applied twice is not a strong ranker.**

**Two paths fail identically, which means the failure is not in the scoring -- it is in what is
being scored.** The composer picks *sentences*; for these questions the answer is often not a
sentence. **The next hypothesis is a different unit, not a better scorer.**

## Wave 126: the unit, and it does not move either

When two **scorers** fail identically (word overlap 0.250, cosine 0.250), the problem is what
is being scored. So the unit was swept:

| window | accuracy | correct / 40 | ms |
|---|---|---|---|
| **1** (default) | 0.250 | 10 | 17.4 |
| 2 | 0.200 | 8 | 16.3 |
| **3** | **0.275** | **11** | 15.8 |
| 4 | 0.250 | 10 | 16.0 |

**Window 3 gains exactly one question out of forty -- that is not a finding.** And window 2 is
*worse*, which is not the shape of a real effect.

**Both obvious levers are now pulled and measured. Neither moves the number.** Three
explanations survive and this benchmark does not distinguish them: the keyword check may be
**understating a working system** (a correct answer phrased differently scores zero); the
retrieval ceiling of 0.675 may be the real limit; or **40 questions cannot resolve 0.025**.

**The recommendation is to enlarge the benchmark before tuning further.**

## What this does not measure

Human-judged answers (needs labels) - why the wrong passage was chosen (a separate
investigation) - the fix - generative answers (`ask` is extractive).
