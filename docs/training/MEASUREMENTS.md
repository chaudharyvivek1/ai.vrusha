# Every measurement, with its interval and its source

**This is the file to read before training anything.** A model needs a number to beat, and a number
without an interval is not a target.

## The target, stated precisely

| measurement | value | 95% interval | what would beat it |
|---|---|---|---|
| **answer accuracy, 1,259 questions** | **0.149** | **[0.13, 0.17]** | **> 0.17 to be distinguishable** |
| answer accuracy, 400 questions | 0.168 | [0.13, 0.20] | > 0.20 |
| **answer accuracy, 110 questions** | **0.427** | **[0.339, 0.521]** | **> 0.52 to be distinguishable** |
| retrieval recall@5, 40 questions | 0.725 | [0.57, 0.84] | > 0.84 |
| retrieval recall@10, scifact | 0.694 | [0.65, 0.74] | > 0.74 — **the honest target** |

**A model scoring 0.16 on 1,259 questions has not beaten 0.149.** The intervals overlap. **0.17 is
the number that would count**, and `PLAN-TEST.md` computes how many questions a comparison needs.

## **The number this file used to lead with was biased**

| items | accuracy | why |
|---|---|---|
| 15 | 0.733 | the first items written — **the easiest ones** |
| 31 | 0.645 | |
| 45 | 0.578 | |
| 57 | 0.509 | |
| 69 | 0.507 | *looked like the floor* |
| 86 | 0.465 | Part 79 complete, ±0.10 |
| **110** | **0.427** | **±0.09 — and the falls track the document, not the size** |

**The items written first are the ones that come to mind, and those are the ones a person already knows
the system answers.** Each addition came from the harder remainder until none was left. **Every step of
the 0.226 fall came from adding items, not from changing code.**

## What has been measured, by subsystem

### Retrieval

| metric | value | interval | source |
|---|---|---|---|
| recall@5, 40 questions, model2vec | **0.725** | [0.57, 0.84] | `bench/registry.py` → `retrieval` |
| recall@5, hash embedder | 0.525 | — | wave 108 |
| recall@10, scifact, hash | **0.694** | [0.65, 0.74] | wave 41 |
| nDCG@10, scifact, hash | 0.478 | not a proportion | wave 41 |
| nDCG@10, scifact, model2vec | **0.604** | not a proportion | wave 42 |
| against SQLite FTS5 | 0.725 vs 0.525 | — | wave 108 |
| the intersection hybrid | does not pay | — | wave 110 |
| the union hybrid | 0.700 → 0.650 | — | wave 143 |
| the lexical reranker | 0.700 → 0.725, p=1.00 | — | wave 153 |

### The answer layer

| metric | value | interval | source |
|---|---|---|---|
| accuracy, keyword check, 40 questions | 0.250 | [0.16, 0.43] | wave 49 |
| the ceiling — answer present in a chunk | **0.675** | [0.47, 0.76] | wave 50 |
| selection loss | **0.63** | — | wave 50 |
| accuracy, verified facts, **110 items** | **0.427** | **[0.339, 0.521]** | wave 174 |
| accuracy, identifier set, 400 items | 0.168 | [0.13, 0.20] | wave 57 |
| accuracy, prose set, 1,259 items | **0.149** | [0.13, 0.17] | wave 62 |
| semantic selection | 0.250 → 0.250, p=0.72 | — | wave 51, 54 |
| window of 3 sentences | 0.250 → 0.275, p=1.00 | — | wave 52, 54 |
| the cross-encoder | **0.733 → 0.333**, p=0.041 | — | wave 142 |

### Safety

| metric | value | interval | source |
|---|---|---|---|
| in-domain recall, 20 pairs | **1.00** | [0.84, 1.00] | wave 44 |
| in-domain precision | **1.00** | [0.84, 1.00] | wave 44 |
| **held-out attack recall, 16 attacks** | **0.25** | — | wave 45 |
| after normalisation | 0.25 → 0.25 | — | wave 45b |
| fuzz: 10,000 mutations | **0 exceptions** | — | wave 93 |

### Performance

| metric | value | source |
|---|---|---|
| compaction | **7,579 → 1,749 tokens (23%)** | wave 27 |
| offload | 25,000 tokens → 15-token pointer, **3.72 ms** | wave 29 |
| worker pool | **3.71×** at 4, **4.84×** at 8 | wave 32 |
| image metadata | 250 images in **33 ms** | wave 92 |
| ingest | 271 documents → 255 stored, 1,501 chunks | wave 149 |
| benchmark suite | **56 benchmarks** | `bench/registry.py` |

## The arithmetic a training run needs

**To resolve a difference of `d` at 95% confidence on a proportion near `p`:**

```
n ≈ (1.96)² · p(1-p) / (d/2)²
```

| to resolve | p = 0.15 | p = 0.65 |
|---|---|---|
| ± 10 points | **49 questions** | **87** |
| ± 5 points | **196** | **350** |
| ± 2 points | **1,225** | **2,184** |

**The prose set (1,259) can resolve ±2 points. The fact set (31) can resolve ±20.**

**That is why `PLAN-TRAIN.md` trains against the prose set and `PLAN-TEST.md` grows the fact set.**

## What is not measured

| not measured | why |
|---|---|
| answer **correctness** by a human | no labels; the fact check is a proxy |
| the `ocr` seam | no Tesseract in the build environment |
| the `render` seam | no Playwright |
| search backends | no API keys; DDG blocks the IP (wave 154) |
| the 7 new languages on real text | no corpora in te/kn/ml/gu/pa/or/as |
| a real PowerPoint file | no PowerPoint here |
