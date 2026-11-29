# The hybrid, measured — and it does not pay

**Wave 110 · `vrusha/eval_sets/baseline.py`, `bench/registry.py`, `tests/test_hybrid.py`**

## The result

| pool | hybrid recall@5 | hybrid ms | vector | FTS5 |
|---|---|---|---|---|
| 5 | 0.525 | 57.7 | 0.725 / 9.9 ms | 0.525 / 1.6 ms |
| 10 | 0.525 | 57.4 | | |
| 20 | 0.700 | 53.6 | | |
| **50** | **0.725** | **61.9** | **0.725 / 10.1 ms** | 0.525 / 1.7 ms |

**The hybrid never beats vector-only.** At the widest pool it **matches** recall at **6× the
latency**; at every narrower pool it is **worse**, because it inherits FTS5's ceiling.

## Why — and it is structural, not a tuning problem

**A reranker can only reorder what the first pass returned.** FTS5 reaches 0.525; the
embedder reaches 0.725. Restricting the embedder to FTS5's candidates **caps it at 0.525**
until the pool is wide enough to contain everything the embedder would have found — and by
then the pool is most of the corpus and the lexical pass has bought nothing.

```
pool=5   hybrid 0.525  =  exactly FTS5's recall   (the ceiling, hit)
pool=50  hybrid 0.725  =  exactly vector's recall (the ceiling, not binding)
```

**There is no pool where the hybrid beats both**, because the two ceilings do not add.

## The bug this found, and it was mine

```
pool=50  hybrid_recall 0.500   baseline_recall 0.225   hybrid_ms 103.45   <- first run
```

Wave 108 measured FTS5 at **0.525**. Here it read **0.225** — and the cause was
`Index.build()`:

```python
CREATE VIRTUAL TABLE IF NOT EXISTS fts_baseline …   # keeps the rows
INSERT INTO fts_baseline …                          # inserts them again
```

**`IF NOT EXISTS` does not clear the table.** Building the index a second time doubled every
row, so `LIMIT 5` returned the same chunk five times and recall collapsed. **The hybrid
built the index a second time**, which is how the bug surfaced.

Fixed with `DELETE FROM fts_baseline` before the insert, and pinned by a test that builds
twice and compares the row counts. **An idempotent-looking constructor that is not idempotent
is a trap for every caller**, and this one had been in the code since wave 108.

## What this means for the project

**Wave 108's recommendation was wrong, and this wave is the correction.** It said *"use FTS5
as a first pass and the vector index to rerank the top 50"* — a plausible design, offered
without measurement, and **measuring it shows it does not pay**.

The honest recommendation now:

| if your budget is | use |
|---|---|
| under ~5 ms per query | **FTS5 alone** — 0.525 at 1.7 ms |
| anything looser | **the vector index alone** — 0.725 at 10 ms |

**Do not build the hybrid.** It costs 6× and matches the better half.

## What this does not rule out

| idea | why it is different |
|---|---|
| FTS5 **union** vector candidates (not intersection) | recall is a union, so it can only help — untested |
| a *better* first pass than FTS5 | the ceiling is FTS5's recall, not the idea of a first pass |
| a bigger corpus | at 273 chunks, pool=50 is a fifth of the corpus; at 100k the trade changes |
| a reranker over the full corpus | that is what the vector index already is |

## Checklist

- [x] the hybrid implemented and measured at four pool sizes (tested)
- [x] **it never beats vector-only** — matching at 6× the cost is the best case
- [x] the structural reason named: **a reranker is capped by its first pass**
- [x] the fallback when the lexical pass finds nothing (tested)
- [x] **`Index.build()` made idempotent** and pinned by a test
- [x] wave 108's recommendation corrected in its own benchmark report
- [x] what the result does not rule out, listed
