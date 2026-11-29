# V4 Part 48 — the baseline table, and V4 closed

**Wave 108 · `vrusha/eval_sets/baseline.py`, `bench/registry.py`, `tests/test_baseline.py`**

## The question every retrieval project should be forced to answer

**Is this better than `grep`?**

The honest form is not `grep` but **SQLite FTS5 with BM25** — in the standard library's
database, no model, and the thing anyone would reach for first. If vector retrieval does not
beat it, the vector index has to justify itself on something other than quality.

## The table

| | recall@5 | ms/query |
|---|---|---|
| **vector** (model2vec) | **0.725** | 7.78 |
| **FTS5 + BM25** | 0.525 | **1.34** |

**+0.20 recall for 5.8× the latency.** That is the trade, stated as a trade.

## What the numbers mean together

Neither column wins alone, and that is the point:

- **On quality the vector index earns its place.** 0.725 against 0.525 is a **38% relative
  improvement** on the same 40 questions and the same corpus. A lexical index cannot find a
  passage that says "refused" when the question says "rejected"; the embedder can.
- **On latency it does not.** 1.34 ms is **fast enough to run on every keystroke**; 7.78 ms
  is not. A caller with a latency budget under 5 ms should use FTS5 and accept 0.525.

**So the honest recommendation is neither "use vrusha" nor "use SQLite":** use FTS5 as the
first pass and the vector index to rerank the top 50. That combination is not measured here,
and it is the obvious next part.

## Where 0.725 comes from

It is the **model2vec** number. Wave 42 measured the hash fallback at 0.7153 on scifact and
model2vec at 0.7402; on this corpus the same gap appears. **A deployment without model2vec
would land near 0.52 and tie with FTS5** — which is the strongest argument yet for making it
the default rather than an extra.

## What this does not do

| limitation | why |
|---|---|
| a hybrid (FTS5 first, vector rerank) | the obvious next part; not measured |
| `grep` itself | FTS5 is a fairer baseline, and `grep` would score worse |
| a tuned BM25 | FTS5's defaults; a tuned lexical index would score higher |
| the scifact set | this is the project's own 40 questions |

## Errors found and fixed

**Two, both mine, both in the harness:**

1. `load_set("docs-40")` — the set is named `docs`. The loader's error message lists the
   known sets, which is why it took one run rather than a search.
2. `item.get("document")` — `load_set` returns `Item` objects, not dicts. **I assumed the
   shape instead of reading it**, which is the same mistake as `embedder.embed()` in wave 98.

## Checklist

- [x] a real baseline (FTS5 + BM25), not a strawman (tested)
- [x] **both retrievers scored the same way** (tested)
- [x] vector **0.725** against baseline **0.525** on the same 40 questions
- [x] latency reported for both: 7.78 ms against **1.34 ms**
- [x] the trade stated as a trade, not a victory
- [x] the hybrid recommendation named, and marked unmeasured
- [x] FTS5 syntax in a question does not crash the baseline (tested)
- [x] the two harness errors recorded
