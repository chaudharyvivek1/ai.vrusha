# Stage 6 — where the errors live, and why gating cannot find them

**Wave 163 · `docs/work/stage6-confidence.md`**

## The last open question

Wave 162 closed with it:

> *A signal that fires where cosine is **confident** — the opposite of a tiebreak. If IDF is only
> informative where cosine is uncertain, then a signal that fires where cosine is confident would be a
> different kind of evidence — and nobody has tested whether one exists.*

**Before building such a signal, one measurement decides whether it could work: does cosine's
confidence predict whether it is right?**

**If confidence isolates the errors, a signal can be gated on it. If it does not, no gating helps.**

## The measurement

**256 questions**, split into thirds by cosine margin (top-1 minus top-5 similarity):

| cosine confidence band | n | accuracy |
|---|---|---|
| **low** (bottom third) | 85 | **0.376** |
| **middle third** | 84 | **0.274** |
| **high** (top third) | 87 | **0.460** |

**Mean margin: 0.0650 when correct, 0.0594 when wrong — a 9% difference.**

## What it says

**Confidence is weakly predictive, and not monotonic.**

- **high (0.460) beats low (0.376)** — confidence carries *some* information, as expected
- **the middle band is the worst (0.274)** — below both neighbours
- **the low band is still 0.376** — cosine is right more than a third of the time where it is *least*
  confident

**Errors are spread across all three bands: 62%, 73% and 54% wrong.**

## Why that closes the gating idea

**A signal gated on low confidence would touch 85 of 256 questions — and cosine is already right on 38%
of them.** The gate would fire where the answers are *most often already correct* among the
uncertain ones.

**And a signal gated on high confidence would touch questions cosine mostly gets right anyway.**

> **Confidence does not isolate the errors, so no gate can put a second signal where the errors are.**

**That is the answer to the last open question, and it is negative.** Not "the signal does not exist",
but **"no lexical signal can be positioned to help, because the position is not identifiable from
confidence."**

## The three gating strategies, all now measured

| strategy | the result |
|---|---|
| **rerank everywhere** (wave 161) | +0.074, **b = 42** — a trade, rejected |
| **rerank near-ties** (wave 162) | b = 5, **+0.00** — safe and useless |
| **rerank by confidence band** (this wave) | **cannot work** — errors are in every band |

**Three strategies, one conclusion: a second lexical signal has nowhere to fire.**

## What would still work, and why it is different

| lever | why confidence does not block it |
|---|---|
| **a cross-encoder** | it does not need a gate — it scores every candidate with learned features |
| **a better embedder** | it improves the *first* signal rather than adding a second |
| **more questions** | p = 0.076 could resolve either way at n ≈ 1,500 |

**The first row is the real conclusion of the training arc.** Gating fails because the errors are
diffuse. **A model that scores every candidate does not need a gate.**

## What this does not do

| limitation | why |
|---|---|
| prove no gate exists | one confidence measure (margin); a different one might isolate |
| test the middle-band anomaly | 0.274 against 0.376 and 0.460 is unexplained |
| measure on a second corpus | 256 questions, `docs/` only |
| test a cross-encoder | not trainable here in 300 s |

**The second row is a real unexplained result** — the middle band being worst is not something this
wave accounts for, and it is recorded rather than smoothed.

## Checklist

- [x] **accuracy measured by cosine confidence band**: 0.376 / 0.274 / 0.460
- [x] **mean margin: 0.0650 correct against 0.0594 wrong** — a 9% difference
- [x] **the conclusion: confidence does not isolate the errors**, so no gate can find them
- [x] **all three gating strategies now measured**, with the result of each
- [x] **the middle-band anomaly recorded as unexplained**, not smoothed over
- [x] **what would still work named**: a model that scores every candidate needs no gate
