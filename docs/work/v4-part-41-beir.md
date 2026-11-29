# V4 Part 41 — BEIR on a real dataset

**Wave 97 · `vrusha/eval_sets/beir.py`, `bench/registry.py`**
**The first outside-dataset measurement in this project.**

## What was blocked, and why it is not any more

Wave 62's loader worked but the download was blocked:

| URL tried then | result |
|---|---|
| `BeIR/scifact/resolve/main/corpus.jsonl.gz` | **404** |
| `public.ukp.informatik.tu-darmstadt.de/.../scifact.zip` | **502** |
| `datasets-server.huggingface.co/rows?...` | **404** |

**The 404s were not a block — the dataset had moved to parquet**, and the file names
changed with it. Asking the HF API for the file list settled it in one call:

```
BeIR/scifact -> ['corpus/corpus-00000-of-00001.parquet',
                 'queries/queries-00000-of-00001.parquet']
```

Those are corpus and queries **without judgements**. `mteb/scifact` carries the same
data in the format the loader already reads:

```
mteb/scifact -> ['corpus.jsonl', 'queries.jsonl', 'qrels/test.tsv', ...]
```

**8.0 MB of corpus, 0.13 MB of queries, 0.01 MB of judgements.** Downloaded in one call.

## The dataset

```
{'name': 'scifact', 'documents': 5183, 'queries': 1109, 'judgements': 339}
```

## The measurement

| | |
|---|---|
| dataset | **scifact** (BEIR) |
| documents | 5,183 |
| judged queries run | **200** of 339 |
| k | 10 |
| **recall@10** | **0.694** |
| **nDCG@10** | **0.478** |
| MRR@10 | 0.422 |
| precision@10 | 0.075 |
| wall clock | 179 s |

A second run on 100 queries gave recall **0.715**, nDCG **0.491** — the same code, so the
difference is which 100 of the 339 queries were drawn, not a change in behaviour.

## What this number means, and what it does not

**It is the first time this project has been scored on judgements it did not write.** The
corpus, the questions and the relevance labels all come from outside; `evaluate()` only
measures what the retriever does with them.

**The embedder was the hash fallback, not model2vec** — `model2vec` is not installed on
this pod. Published BM25 on scifact reports nDCG@10 ≈ 0.66, so **0.478 is well below a
lexical baseline**, and that is the expected shape for a hash embedder: it matches
substrings, not meaning.

**So the honest claim is narrow:** *the pipeline retrieves 69% of the relevant documents
within ten on an outside corpus, using its weakest embedder.* The number that would say
something about quality needs model2vec installed, and that is the next run.

## Errors found and fixed

**One, and the test caught it:** the benchmark registry test compares the registered
benchmarks against an explicit list, and the new `beir_real` entry was not added to it.
**A list that must be updated by hand is a list that will drift** — the test is doing its
job, and the drift it prevents is exactly the one wave 89's docs index had.

## What this does not do

| limitation | why |
|---|---|
| the other 139 judged queries | time; 200 already took 179 s |
| a lexical baseline on the same set | that is Part 48 |
| model2vec on scifact | not installed here; the next run |
| the full 1,109 queries | only 339 have judgements |
| caching in CI | the dataset is 8 MB and is **not** committed; `bench_beir_real` reports zeros when it is absent |

## Checklist

- [x] a real BEIR dataset downloaded and loaded (**5,183 docs, 339 judgements**)
- [x] **scored on someone else's judgements** — recall@10 0.694, nDCG@10 0.478
- [x] the loader that already existed needed **no change** to read it
- [x] the run is reproducible: 200 queries, k=10, 179 s
- [x] the embedder is named (**hash fallback**), and the consequence stated
- [x] the benchmark reports zeros when the dataset is absent, so CI stays green
- [x] the registry-list drift found by a test
- [ ] model2vec on the same set — the next run
