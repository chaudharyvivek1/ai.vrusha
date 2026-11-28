# Retrieval, re-run on one machine

**Benchmark:** `retrieval` · **measures:** 40 questions, same code, one pod · **run:** 2026-11-28

## Why this report exists

The headline numbers in `docs/benchmarks/` were produced across **seven pods**. Wave
73 proved the same code reads **69.6 ms** on one machine and **~450 ms** on another —
a 7x difference with no code change. A number without its machine is not comparable
to anything.

## The numbers, on this pod

| embedder installed | `query_ms` | `recall@5` | `nDCG@10` | `model2vec` |
|---|---|---|---|---|
| none (hash fallback) | 12.26 | **0.475** | 0.349 | 0 |
| **model2vec** | **10.66** | **0.700** | **0.576** | 1 |

Pod: **2 cores**, load 1 min **0.00**, Python 3.12.

## What reproduces, and what does not

| | |
|---|---|
| **quality** — recall@5 0.700, nDCG@10 0.576 | **reproduces exactly** across pods |
| **latency** — 9–17 ms | **varies with the pod**, by up to 2x |

That is the useful split: the *retrieval* is stable, the *timing* is not. Every
latency figure in this repository should be read as a range on a shared 2-vCPU
machine, and every quality figure as reproducible.

## The `model2vec` flag earned its place again

Without model2vec installed the same benchmark reports **recall@5 0.475**, and the
flag says `model2vec=0`. That single field is the difference between "the retriever
got worse" and "the optional embedder is missing" — the exact confusion it was added
to prevent in wave 26.

## Method

`python -m bench.registry`, `bench_retrieval()`, 40 questions, in-process. Pod
fingerprint now recorded by `pod_fingerprint()`.
