# The decision — what to do about the answer layer

**PLAN-V5 Part 82.** Written after waves 157–176, which measured the thing this decides.

**This is a decision, not a summary.** The evidence is in `docs/work/`; the numbers are in
`docs/BENCHMARK-LEDGER.md` and `docs/training/TRAINING-RESULTS.md`.

---

## The question

**The answer layer scores 0.408 [0.339, 0.521] on 110 verified facts, against a retrieval ceiling of
0.806.** Composition throws away **half** of what retrieval delivers, and the loss has not moved in over
a hundred waves.

**Three options were on the table. One is chosen.**

---

## What the evidence says

**1. The loss is not one problem.** Waves 175–176 measured it per document:

| document | ceiling | answer | loss | what fails |
|---|---|---|---|---|
| `ADDRESS.md` (27) | **0.926** | 0.407 | **0.519** | **selection** |
| `MODEL.md` (17) | 0.765 | 0.294 | **0.471** | **selection** |
| `AGENTS.md` (12) | **0.500** | 0.083 | 0.417 | **retrieval** |
| `ANN.md` (9) | 0.778 | 0.556 | **0.222** | neither, mostly |

**Retrieval quality does not predict composition quality.** The best-retrieving document has the worst
loss.

**2. Every cheap selector has been tried and failed.** Six signals, four rejected:

| signal | result |
|---|---|
| `identifier_bonus` | **accepted** — p<0.0001 |
| `year_bonus` | **accepted** — p<0.0001 on prose, inert on docs |
| `semantic_selection` | rejected — changes 8 answers, nets zero |
| `prose_bonus` | rejected — fires on 92.7% |
| `proper_bonus` | rejected — **significant regression**, p=0.0012 |
| IDF overlap | rejected — p=0.076, b=42 |
| a trained 4-feature reranker | rejected — +2 of 200, noise |

**3. Gating a second signal cannot work.** Accuracy by cosine confidence band: **0.376 / 0.274 /
0.460** — the errors are in every band, so no gate can put a signal where they are.

**4. A cross-encoder is the one untested direction** — and it does not fit in a 300-second CPU call.

---

## The options, with their costs

| option | what it means | cost | expected effect |
|---|---|---|---|
| **A. Accept the loss** | document the number, stop trying to beat it with heuristics | **none** | 0.408 stays; the claim stays honest |
| **B. Train a cross-encoder** | score every candidate with learned features | **hours of GPU time**, plus a training harness | unknown; the only untested direction |
| **C. Fix retrieval for endpoint-heavy documents** | chunk by endpoint, not by line | **days**; touches ingest and chunking | `AGENTS.md` 0.500 → ? |

---

## The decision

> **Do A now, C next, and B only when a GPU is available.**

**Reasoning, in the order it matters:**

**1. A is not "giving up" — it is refusing to publish a number the system does not earn.** The pooled
0.408 is now stated with an interval, per document, with the two failure modes named. **That is a more
useful artefact than a 0.45 produced by a signal that regresses 42 questions.**

**2. C is cheaper than B and targets a measured defect.** `AGENTS.md` retrieves at 0.500 because twelve
endpoints share one page of vocabulary. **Chunking by endpoint is a bounded change to a component that
already exists** — and its effect is measurable on the same 12 items, immediately.

**3. B is the right eventual answer and the wrong next one.** A cross-encoder needs **> 300 seconds of
CPU per run**, and everything else it needs is already built: the pairs (3,800 hard rows), the five
gates, and a gate record that has already rejected two candidates. **When a GPU exists, B costs a day,
not a month.**

---

## What would overturn this decision

**The decision is conditional, and each condition has a measurement behind it:**

| if this happens | then |
|---|---|
| chunking lifts `AGENTS.md` ceiling above 0.75 | **C was right; extend it to `EXTRACT.md`** |
| a GPU becomes available | **B becomes the next part, not the last** |
| someone supplies ~340 verified facts **per document** | the per-document ordering becomes established, and C/B are targeted rather than guessed |
| a heuristic beats 0.408 with **b = 0** and p < 0.05 | **A was wrong; take it** |

**The last row is the one that keeps this honest.** The gates are not a rubber stamp — they have
rejected four signals and two candidates. **A future signal that passes them wins, whatever this page
says.**

---

## What this decision does not do

| not decided | why |
|---|---|
| whether to keep the answer layer at all | it is 0.408, not 0.0; it is worth keeping |
| how much retrieval work is worth | unmeasured |
| whether the 0.63 loss figure in older docs is still right | **it is not** — wave 176 measures 0.398 pooled, 0.519 on `ADDRESS.md` |
| a target for the answer layer | a target set without a fix in mind is a wish |

**The third row corrects the record:** `ANSWER-SELECTION.md` and the README still say **0.63** selection
loss. **Wave 176 measures 0.398 pooled.** The 0.63 was measured on the old 15-item set and on the whole
corpus rather than per document. **This page supersedes it.**

---

## The one-line decision

**Accept 0.408 [0.339, 0.521] and say so; fix chunking for endpoint-heavy documents next; train a
cross-encoder when a GPU exists — and let the five gates, not this page, decide any future signal.**
