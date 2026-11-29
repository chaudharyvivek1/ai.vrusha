# Two embedders, side by side

**Benchmark:** `embedders` · **measures:** two embedders: throughput, side by side · **run:** 2026-11-29

## Quality, on the same 100 judged queries of scifact

| embedder | recall@10 | nDCG@10 | MRR@10 | wall clock |
|---|---|---|---|---|
| hash (256 dims) | 0.7153 | 0.4906 | 0.4352 | 148 s |
| **model2vec** (256 dims) | **0.7402** | **0.6035** | **0.5664** | **123 s** |

## Throughput

| embedder | docs/s | ms/doc |
|---|---|---|
| hash | 2,068 | 0.48 |
| **model2vec** | **96,819** | **0.01** |

## The finding

**model2vec is ~47x faster to embed than the hash fallback, and better on every quality
metric.** The hash embedder was treated since wave 26 as *the cheap option* -- the thing you
fall back to when the model is not installed. **It is neither cheap nor good:** it hashes
character trigrams, which is more work per document than a distilled model that is mostly a
table lookup, and it matches substrings rather than meaning.

So "fall back to hash" was always the wrong direction, and the `model2vec=0` flag in every
benchmark was reporting a **worse and slower** configuration as if it were a safe default.

## Where 0.604 sits

Published BM25 on scifact reports nDCG@10 around **0.66**. model2vec at **0.604** is within
**0.06 of a strong lexical baseline**, on a 2-vCPU pod with no GPU. The hash fallback at
0.491 was **0.17 below** it.

## What this does not measure

A sentence-transformer (needs `torch`, ~2 GB, not a core dependency) · a neural reranker on
top · the other 239 judged queries · quality on this project's own business corpus.
