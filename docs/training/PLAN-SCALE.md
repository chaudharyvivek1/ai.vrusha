# PLAN-SCALE — making it bigger without breaking it

**Scaling is not "more data".** It is: every component has a limit, and this plan names each limit,
the number where it bites, and what to do at that number.

## The limits, measured or arithmetic

| component | current | the limit | what happens there |
|---|---|---|---|
| **SQLite exact scan** | 1,501 chunks | **~10⁵ chunks** | every query scans; latency goes linear |
| **BM25 (FTS5)** | 1,501 | **~10⁶** | fine; SQLite handles it |
| **vectors, float32** | 1,501 × 256 | **~10⁶** | 1 GB of vectors; RAM-bound |
| **sig_bands (LSH)** | 24,016 rows | ~10⁶ | 4 bands/chunk; grows linearly |
| **the graph** | 332 edges | **~10⁴ edges** | community detection goes quadratic |
| **the answer composer** | 20 candidates | **~50** | a cross-encoder at 60 candidates allocated 755 MB (wave 140) |
| **compaction** | 23% of tokens | — | works at any size |
| **worker pool** | 3.71× at 4 | **~8 workers** | 4.84× at 8; beyond that the GIL |

## Phase 1 — 10⁵ chunks (10× today)

**What breaks first: the exact vector scan.** 10⁵ × 256 floats × 4 bytes = **102 MB**, and a
brute-force cosine is 10⁵ × 256 multiply-adds per query — about **10 ms** on one core.

| what to do | cost | the measurement that decides |
|---|---|---|
| **sqlite-vec** (the backend already exists) | a dependency | recall@5 against the exact scan |
| **centroids** (the table already exists, 0 rows) | an index build | how many centroids before recall drops |
| **sig_bands LSH** (already populated) | none | candidate recall at 10⁵ |

**The rule:** `docs/ANN.md` already holds the ANN survey and a 200,000-vector benchmark
(`/scratch/saved/ann_bench_200k.json`). **Read it before building anything.**

## Phase 2 — 10⁶ chunks

**What breaks: RAM.** 10⁶ × 256 × 4 bytes = **1 GB** of float32 vectors, plus the SQLite cache.

| lever | the trade |
|---|---|
| **int8 quantisation** | 4× less RAM, some recall loss — **measure the loss, do not assume it** |
| **float16** | 2× less RAM, near-lossless |
| **shard by address** | each shard searches its own region; needs a router |
| **disk-backed (sqlite-vec)** | slower, no RAM ceiling |

**The measurement that decides:** recall@10 and latency at 10⁶, against the 0.694 scifact baseline.

## Phase 3 — the graph at 10⁴ edges

**Community detection is quadratic in the worst case.** 332 edges is instant; 10⁴ is not.

| lever | the trade |
|---|---|
| sample the graph for community detection | faster, less stable communities |
| incremental update | complex, and the graph already rebuilds in one pass |
| **do not scale the graph** | the graph is a business-prose feature (wave 91); it may not be worth scaling |

**The honest option is the third.** The graph measured **0 edges** on news and **8** on arXiv. **A
component that only works on one genre should not be the thing that blocks scale.**

## Phase 4 — the answer layer at scale

**This is where scale does not help.** The answer layer is at **0.149 [0.13, 0.17]** on 1,259
questions. **Ten times the documents does not move that number** — wave 50 measured the ceiling at
**0.675**, so retrieval has headroom and selection does not.

| lever | the effect |
|---|---|
| more documents | retrieval recall may rise; **accuracy is capped by selection** |
| a better embedder | retrieval only |
| **a trained selector** | **the only lever that touches accuracy** — see `PLAN-TRAIN.md` |
| more answer labels | makes the measurement trustworthy, not the system better |

## What scaling costs, in one table

| to this size | the new bottleneck | the first thing to change |
|---|---|---|
| 10⁴ chunks | nothing | — |
| **10⁵ chunks** | exact vector scan, ~10 ms/query | sqlite-vec or centroids |
| **10⁶ chunks** | **RAM, 1 GB of vectors** | int8 or sharding |
| 10⁷ chunks | everything | a different database |

## What this plan does not promise

| not promised | why |
|---|---|
| linear speedup with workers | 4.84× at 8, then the GIL |
| that the graph scales | it may be better to drop it |
| that scale improves accuracy | wave 50 says the ceiling is selection |
| a distributed system | SQLite is the single source of truth, deliberately |

## The order

```
1. read docs/ANN.md and the 200k benchmark before building anything
2. measure at 10⁵ with sqlite-vec: recall and latency
3. if RAM binds at 10⁶, quantise — and measure the recall loss
4. do not scale the graph until it works on more than one genre
5. scale the selector, not the corpus, if the goal is accuracy
```
