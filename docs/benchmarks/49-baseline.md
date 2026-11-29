# Vector retrieval against SQLite FTS5 + BM25

**Benchmark:** `baseline` · **measures:** vector retrieval against SQLite's own full-text
search · **run:** 2026-11-29

## The numbers

| | recall@5 | ms/query |
|---|---|---|
| **vector** (model2vec) | **0.725** | 7.78 |
| **FTS5 + BM25** | 0.525 | **1.34** |

40 questions, the project's own `docs` corpus, k=5.

## What they mean together

**+0.20 recall for 5.8x the latency.** Neither column wins alone:

- **On quality the vector index earns its place** -- 0.725 against 0.525 is a 38% relative
  improvement. A lexical index cannot find a passage that says "refused" when the question
  says "rejected"; the embedder can.
- **On latency it does not** -- 1.34 ms runs on every keystroke; 7.78 ms does not.

**The honest recommendation is neither "use vrusha" nor "use SQLite":** use FTS5 as the
first pass and the vector index to rerank the top 50. **That combination is not measured
here.**

## Where 0.725 comes from

It is the **model2vec** number. A deployment without model2vec lands near 0.52 and **ties
with FTS5** -- which is the strongest argument yet for making it the default rather than an
extra.

## What this does not measure

A hybrid (FTS5 first, vector rerank) - `grep` itself (FTS5 is the fairer baseline and `grep`
scores worse) - a tuned BM25 (these are FTS5 defaults) - the scifact set.
