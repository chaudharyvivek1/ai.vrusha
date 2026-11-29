# Wave 164 — the training record, on one page

**`docs/training/TRAINING-RESULTS.md`** — seven stages, four findings, one next step.

**The first honest sentence of the page: nothing in the record beat the target.**

| finding | the number |
|---|---|
| a fake result was caught before it shipped | 0.620 was `fact in text` — **the label**; weight **4.177** |
| the second signal fails where the first does | IDF +0.074 everywhere, **+0.00** near-ties |
| safe by restriction, not useful | b **42 → 5**, gain **+0.074 → −0.004** |
| gating cannot work | accuracy by band **0.376 / 0.274 / 0.460** |

**The one next step: a model that scores every candidate does not need a gate** — and it needs more
than 300 seconds of CPU per run, which this environment does not have.

Full detail: [`docs/training/TRAINING-RESULTS.md`](../training/TRAINING-RESULTS.md).
