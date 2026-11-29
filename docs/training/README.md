# Training data — everything a model run needs, in one folder

**This folder exists because the measurements are the training signal.** Every benchmark number,
every work log and every corpus in this repository, collected so a training run can read them
without crawling the tree.

| file | what it is | machine-readable |
|---|---|---|
| `benchmark-catalogue.json` | every benchmark, its name and what it measures | **yes** |
| `work-log-index.json` | all 112 work logs, with titles | **yes** |
| `MEASUREMENTS.md` | every number with its interval and its source | readable |
| `DATASETS.md` | every corpus, its size, its licence, and how to rebuild it | readable |
| `PLAN-TRAIN.md` | how to train a model on this | — |
| `PLAN-SCALE.md` | how to make it bigger without breaking it | — |
| `PLAN-TEST.md` | how to test and benchmark it | — |

## The one thing to read before any training run

**The repository's honest state is 0.149 on 1,259 questions, and the interval is [0.13, 0.17].**

That is not a good number. **It is a measured one**, and a model trained to beat it needs to beat
**0.13** to be distinguishable from the current pipeline at 95% confidence.

**A model that scores 0.16 has not beaten anything.** `MEASUREMENTS.md` has the arithmetic.

## What is NOT here

| not here | why |
|---|---|
| the trained model | there isn't one; `vrusha/generate/` has a tiny LM that needs torch |
| the database | it is built, not committed — see `docs/DRIVE-SYNC.md` |
| human answer labels | the honest gap; `PLAN-TEST.md` says what they would cost |
| web corpora | five hosts answer 502 from the build environment |
