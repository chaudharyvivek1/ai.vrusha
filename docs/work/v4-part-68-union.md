# V4 Part 68 — the union hybrid, and the rule that covers both hybrids

**Wave 143 · `vrusha/eval_sets/baseline.py`, `tests/test_union.py`**

## What was left untested

Wave 110 tested the **intersection** hybrid — FTS5 picks candidates, the embedder reranks — and it
did not pay. Its note said:

> *FTS5 **union** vector candidates (not intersection) — recall is a union, so it can only help —
> untested.*

**This wave tested it. It does not help either.**

## The measurement

| pool | vector alone | **union** |
|---|---|---|
| 20 | **0.700** (10.7 ms) | 0.650 (84.3 ms) |
| 50 | **0.700** (10.5 ms) | 0.600 (87.5 ms) |

**Worse on recall, 8× the latency.** And **bigger pools make it worse**, which is the clue.

## Why a union can lose, which sounds impossible

`A ∪ B` is never smaller than `A` — **so the union cannot lose *candidates*.** But it can lose
**recall at k**, and that is what happened:

**The ranker is fixed** — cosine similarity over the candidate set. Adding lexical candidates
**gives the ranker more chances to place a wrong one in the top 5**, and the right one falls out.

**More candidates is only good news if the ranker can tell them apart. This one cannot** — it is
the same embedder that scores 0.700 on its own.

## The rule that covers both hybrids

```
intersection   cannot return what the first pass did not fetch   (wave 110)
union          cannot rank what the second pass added            (wave 143)
```

**Both fail, for opposite reasons and the same cause:**

> **With a fixed ranker, the size of the candidate set does not help. Only the quality of the
> ranker does.**

**That is why wave 142's cross-encoder — an actual ranker improvement — was the right thing to
try.** It failed for a different reason (no domain knowledge), not because ranker quality is the
wrong lever. **The lever is right; the model was wrong.**

## What this does not do

| limitation | why |
|---|---|
| prove a union never helps | it helps when the ranker improves with more candidates — a cross-encoder does, a bi-encoder does not |
| test a better ranker | wave 142 did, and it lost for a different reason |
| explain why pool 50 is worse than 20 | more candidates, same ranker — the effect is monotone here |
| change any default | `union()` is a measurement function, not wired into `retrieve` |

## Checklist

- [x] **the union built and measured at two pool sizes** (tested)
- [x] **0.700 → 0.650 / 0.600, at 8× the latency** — worse (tested)
- [x] **the mechanism named**: a union cannot lose candidates, but it can lose recall at k
- [x] the **rule covering both hybrids**, with each failing for its own reason
- [x] the link to wave 142: **ranker quality is the right lever; that model was the wrong one**
- [x] **not wired into `retrieve`** — it is a measurement, and it lost
