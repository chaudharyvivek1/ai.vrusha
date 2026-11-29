# V4 Part 42 — the embedder comparison

**Wave 98 · `bench/registry.py`, `docs/benchmarks/43-embedders.md`**
**The measurement that turns Part 41's 0.478 into a decision.**

## The same 100 judged queries, two embedders

| embedder | recall@10 | nDCG@10 | MRR@10 | scifact wall clock |
|---|---|---|---|---|
| hash (256 dims) | 0.7153 | 0.4906 | 0.4352 | 148 s |
| **model2vec** (256 dims) | **0.7402** | **0.6035** | **0.5664** | **123 s** |

**model2vec is +0.113 nDCG** (0.491 → 0.604) and **+30% MRR** (0.435 → 0.566), on the same
5,183 documents and the same 100 queries.

## The result that matters more than the quality

```
hash          2,068 docs/s   (0.48 ms/doc)
model2vec    96,819 docs/s   (0.01 ms/doc)
```

**model2vec is ~47× faster to embed than the hash fallback.**

That is the finding this part existed to produce, and it inverts an assumption the project
has carried since wave 26: the hash embedder was treated as *the cheap option*, the thing
you fall back to when the model is not installed. **It is neither cheap nor good.** It
hashes character trigrams — more work per document than a distilled model that is mostly a
table lookup — and it matches substrings rather than meaning.

**So "fall back to hash" was always the wrong direction**, and the `model2vec=0` flag in
every benchmark was reporting a *worse and slower* configuration as if it were a safe
default.

## Where 0.604 sits

Published BM25 on scifact reports nDCG@10 ≈ **0.66**. model2vec at **0.604** is within
**0.06 of a strong lexical baseline**, on a 2-vCPU pod with no GPU, in 123 seconds for
5,183 documents and 100 queries. The hash fallback at 0.491 was **0.17 below** it.

## What this does not measure

| limitation | why |
|---|---|
| a sentence-transformer | needs `torch`, ~2 GB; not installed here and not a core dependency |
| a neural reranker on top | `rerank.py` has a cross-encoder seam; Part 16 declined it on OOM |
| the other 239 judged queries | time budget; 100 is enough to separate 0.49 from 0.60 |
| quality on *this project's* corpus | scifact is scientific prose; the company corpus is business prose |

## Errors found and fixed

**One, in my own measurement script:** I called `embedder.embed(texts)`, and the method is
`encode()`. The `AttributeError` came from `HashEmbedder`, which has no `embed` — a name I
assumed rather than read. Fixed by reading the class.

## Checklist

- [x] two embedders on the same judged queries (tested by running them)
- [x] **model2vec: nDCG 0.491 → 0.604, MRR 0.435 → 0.566**
- [x] **model2vec is ~47× faster to embed than hash**
- [x] the conclusion stated: the "cheap fallback" is neither cheap nor good
- [x] 0.604 placed against BM25's ≈ 0.66 on the same dataset
- [x] a benchmark that reports both throughputs side by side
- [x] what it does not measure written down
