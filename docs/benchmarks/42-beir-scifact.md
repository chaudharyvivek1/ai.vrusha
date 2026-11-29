# scifact, a real BEIR set

**Benchmark:** `beir_real` · **measures:** a real BEIR set, when it is on disk · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| dataset | **scifact** |
| documents | 5,183 |
| judged queries run | 200 of 339 |
| **recall@10** | **0.694** |
| **nDCG@10** | **0.478** |
| MRR@10 | 0.422 |
| precision@10 | 0.075 |
| wall clock | 179 s |

## Why this report exists

**The first measurement in this project scored on judgements it did not write.** The
corpus, the questions and the relevance labels all come from BEIR; `evaluate()` only
measures what the retriever does with them.

## What it means, and what it does not

**The embedder was the hash fallback, not model2vec** -- model2vec is not installed on this
pod. Published BM25 on scifact reports nDCG@10 around 0.66, so **0.478 is well below a
lexical baseline**, which is the expected shape for a hash embedder: it matches substrings,
not meaning.

The honest claim is narrow: *the pipeline retrieves 69% of relevant documents within ten on
an outside corpus, using its weakest embedder.* The number that would say something about
quality needs model2vec installed.

## Reproducing it

```
python -c "download mteb/scifact corpus.jsonl, queries.jsonl, qrels/test.tsv to /tmp/scifact"
VRUSHA_BEIR=/tmp/scifact python -m bench.registry
```

The dataset is 8 MB and is **not** committed; the benchmark reports zeros when it is absent,
so CI stays green.
