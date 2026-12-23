# PLAN-V7 — the evidence reorders the work

**Written 2026-12-23.** V6 ordered the work by ambition: build the model, then
measure. An external audit of the recorded benchmarks changed the order, not the
goal. This file is the order. `docs/MASTER-PLAN-V6.md` still holds the milestones;
where the two disagree, this one wins, because it is written after the measurement.

---

## 1. The two numbers that moved the plan

| what | measured | source |
|---|---|---|
| retrieval recall@5 | **72.5%** | 40-question set |
| retrieval ceiling (wave 176) | **80.6%** | diagnostic run |
| answer accuracy, same run | **40.8%** | diagnostic run |
| prose fact accuracy | **14.9%** | 1,259 questions |
| identifier accuracy | **16.8%** | 400 questions |
| SciFact nDCG@10 | **60.35%** | 100-query subset |

**The retrieval is not the problem. The composer is.** The information is in the
context 80.6% of the time and reaches the answer 40.8% of the time. That 40-point
gap is the largest measured defect in the system, and closing it needs no GPU, no
API key and no trained model.

**And the SciFact number is not yet comparable.** 60.35% was measured on a
100-query subset while the published systems were not, so the real distance to
BM25's 66.5% is currently unknown. You cannot close a gap you cannot measure.

---

## 2. The three targets

Each is checkable by someone who does not trust this repository.

**T1 — Beat BM25 on SciFact.** nDCG@10 ≥ **66.5%**, on the **full judged set**, with
`n` and a 95% interval. BM25 is the baseline everyone assumes a retrieval system
cannot lose to. Losing to it is the finding that matters; beating it is the claim
worth making.

**T2 — Close the composition gap.** Answer accuracy ≥ **70% of the retrieval
ceiling**, up from 51% today (40.8 of 80.6). The ceiling moves as retrieval
improves, so this is a ratio, not a fixed number: it asks the composer to stop
throwing away what the store found.

**T3 — Make context efficiency a result, not an anecdote.** Equal or better
accuracy at **≤ 1/10th the context**, on **≥100 questions**, with intervals. The
96%-less-context result on three facts is a demonstration. On a hundred questions
with an interval it is a product claim, and it is the one axis where a CPU-only
system beats a frontier model on merit rather than on price.

---

## 3. The phases, in order

### Phase 0 — make the numbers comparable (before anything else)

Nothing else is worth doing until the instrument is trustworthy. Three tasks:

- **`p0-scifact-full`** — run SciFact on the full judged set, not 100 queries.
  Report nDCG@10, n, and a 95% interval. This single number decides whether T1 is
  a 6-point climb or already met.
- **`p0-composition-metric`** — build the composition gap as a permanent
  benchmark: for every question, record whether the retrieved set contained the
  answer, and whether the composer emitted it. Four outcomes, not two:
  found-and-said, found-and-dropped, missed-and-said, missed-and-dropped. Wave 176
  found this gap by hand; this makes it a metric that runs every hour.
- **`p0-ledger-split`** — split the benchmark ledger by configuration. The external
  audit found historical measurements from different configurations and sample
  sizes mixed together. A number without its configuration is not comparable, and
  a ledger that mixes them is a ledger that lies by omission.

### Phase 1 — composition, where the points are

- **`p1-answer-window`** — rewrite answer-window selection: sentence scoring, and
  coverage of the retrieved set rather than the top-ranked chunk. Success is
  measured by `p0-composition-metric`, not by an impression.
- **`p1-refusal`** — refusal is currently unverified. Build the unanswerable set
  first, then measure: target ≥90% refused on unanswerable, ≤10% refused on
  answerable. A model that answers what it cannot support is worse than one that
  says "not in the corpus".
- **`p1-remeasure`** — re-measure prose (1,259) and identifier (400) with
  intervals, and derive the new ceiling from the same run. No comparison across
  configurations.

### Phase 2 — retrieval quality

- **`p2-hybrid`** — BM25 alone scores 66.5 and the dense path 60.35. The store
  already fuses by rank, so a proper hybrid of the two should exceed both. This is
  the cheapest available win and it is tried **before** swapping embedders.
- **`p2-embedder`** — only if the hybrid falls short: test one better CPU
  embedder. Fusion beats substitution, so substitution is the fallback.

### Phase 3 — security

- **`p3-hostile`** — held-out hostile input detection is 25% (4 of 16). Target 90%
  on inputs the scanner has not seen. This is testable without a model, and it is
  the kind of gap that gets a system rejected before anyone reads its accuracy.

### Phase 4 — the model, and only now

- **`p4-train-8m`** — the `tiny` preset on a real corpus.
- **`m3-dataset`** (already queued) supplies it.

**The acceptance test changed.** The model must beat the baseline *as it will be
after Phases 1–3*, not the 14.9% that exists today. If Phase 1 lifts prose accuracy
to 40%, an 8M model reaching 45% is a win and one reaching 30% is a regression
dressed as progress. Training before the baseline is fixed measures the model
against a broken instrument.

### Phase 5 — the differentiator

- **`p5-context-efficiency`** — T3 as a controlled experiment: ≥100 questions,
  equal or better accuracy at ≤1/10th the context, with intervals.

---

## 4. What this changes from V6

| V6 | V7 |
|---|---|
| M3 dataset → M4 train → … → M7 answer | answer and composition **first**, training fourth |
| targets were self-made question sets | T1 is an externally published benchmark |
| the retrieval-to-answer gap was found by hand in wave 176 | it is a metric that runs hourly |
| the model's acceptance test was a fixed 0.149 baseline | it is the baseline as it stands when training starts |
| 30 hours of training before the largest measured defect | 6 hours of composition work before any training |

**What does not change:** the goal in `meta`, the six hourly lanes and their
schedule, the four audit tiers, the fixer and its merge gate, the one-writer rule,
and every rule in `docs/SCOPE.md`. This plan reorders the queue. It does not touch
the loop.

---

## 5. What is explicitly not done

- **No SWE-Bench Pro, MMLU-Pro or GPQA comparison.** Vrusha is not an evaluated
  model on those, and placing it in that table would be the misleading ranking the
  external audit itself refused to produce.
- **No parameter-count race.** `docs/SCOPE.md` §1 stands: the gap is ~30,000× in
  parameters and ~10⁸× in training compute, and no language or framework closes it.
- **No benchmark on a subset without saying so.** Every number carries its `n`.

---

## 6. How this plan is wrong

Stated in advance, so it can be checked rather than defended.

1. **If SciFact on the full set comes back above 66.5%**, T1 is already met and
   Phase 2 collapses to a verification. The plan was written on a subset number and
   a subset number can be wrong in either direction.
2. **If the composition gap is small on a real sample**, Phase 1 shrinks and Phase
   4 moves up. Wave 176's 40.8 against 80.6 is one diagnostic run, not a settled
   fact.
3. **If the hostile-input set cannot be expanded beyond 16**, the 90% target is
   measured on a set too small to mean anything, and `p3-hostile` must build the
   set before it can measure against it.
