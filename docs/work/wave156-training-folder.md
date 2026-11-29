# Wave 156 — the training folder

**`docs/training/` — nine files: two machine-readable indexes and seven documents.**

The folder exists because **the measurements are the training signal**. Everything a model run needs,
in one place, so a training run does not crawl the tree.

| file | machine-readable |
|---|---|
| `benchmark-catalogue.json` | **yes** — every benchmark |
| `work-log-index.json` | **yes** — every work log |
| `MEASUREMENTS.md` | every number with its interval and its source |
| `DATASETS.md` | every corpus, its size, its licence, how to rebuild it |
| `PLAN-TRAIN.md` · `PLAN-SCALE.md` · `PLAN-TEST.md` | the three plans |

**The target was written before any training: beat 0.149 [0.13, 0.17]. A model scoring 0.16 has beaten
nothing.**

**The honest inventory: 1,659 (question, document, fact) triples and zero answer labels.**

Full detail: [`docs/training/README.md`](../training/README.md).
