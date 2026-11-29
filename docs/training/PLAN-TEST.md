# PLAN-TEST — how to test and benchmark a model here

**The testing problem this project already solved:** it learned, across 155 waves, that **a number
without an interval is not a measurement**, and **a change without a paired test is not an
improvement**. This plan carries that forward.

## The four instruments, all built

| instrument | where | what it answers |
|---|---|---|
| **the interval** | `bench/registry.py` → `wilson()` | *how precise is this number?* |
| **the paired test** | `evaluate.mcnemar()` | *did this change help, on the same questions?* |
| **the ceiling** | `evaluate.answers()` → `ceiling` | *was the answer even available?* |
| **the bootstrap** | `evaluate.bootstrap_interval()` | *what is the range, from the data itself?* |

**Every one of them exists and is tested.** A new model is judged with these, not with a new tool.

## The five gates every model must pass

| gate | the check | the number that must hold |
|---|---|---|
| **1. paired** | McNemar, same questions, old vs new | **p < 0.05** |
| **2. interval** | Wilson on the new set | the intervals must **not overlap** |
| **3. regression** | every question right before, right now | **b = 0** |
| **4. cost** | ms per answer, model size, RAM | recorded, not judged |
| **5. scope** | which corpora it was trained on | stated before the result is quoted |

**Gate 3 is the one that catches trades.** Wave 51's semantic selection fixed 4 and broke 4 — same
accuracy, **and it would fail gate 3.**

## The test sets, and what each can resolve

| set | items | resolves | use it for |
|---|---|---|---|
| **prose_facts** | **1,259** | **±2 points** | **the headline number** |
| quantity | 600 | ±4 points | question-shaped signals |
| identifier_set | 400 | ±5 points | identifier behaviour |
| answer_facts | 31 | **±20 points** | nothing precise — a smoke test |
| docs (retrieval) | 40 | ±27 points | retrieval smoke test |
| **scifact** | **200 queries** | ±7 points | **the only outside-label test** |

**The rule: quote the set that can resolve the claim.** A 31-item set cannot support a claim about a
2-point difference, and waves 55–71 quoted it as if it could.

## The arithmetic to size a test

```
n ≈ (1.96)² · p(1-p) / (d/2)²
```

| to resolve | at p=0.15 | at p=0.65 |
|---|---|---|
| ± 10 points | 49 | 87 |
| ± 5 points | 196 | 350 |
| ± 2 points | 1,225 | 2,184 |

**Before designing a test, compute n. Wave 61 ran a 400-item test, read p=0.16, and concluded a rule
was false — the rule was true and the test was too small.**

## What to test, in order

### 1. Does it run at all (smoke)
`vrusha doctor` · `pytest -q` · `python -m bench.registry` — **all three must pass before a number is
quoted.**

### 2. Does it not regress (the existing suite)
**1,215 tests.** A model that breaks one of them is not a candidate, whatever its accuracy.

### 3. Does it beat the target (the measurement)
```
old: 0.149 [0.13, 0.17]
new: ??? — needs > 0.17 with a non-overlapping interval
```

### 4. Is it faster or slower (the cost)
**Recorded, not optimised.** Wave 142's cross-encoder lost on accuracy *and* cost 50× the latency —
both facts matter, and neither decides alone.

### 5. Does it hold outside this project (the generalisation)
**scifact is the only corpus with labels this project did not write.** A model that improves `docs/`
and not scifact has learned this project's vocabulary.

## The benchmarks, and how to read them

```bash
python -m bench.registry          # 56 benchmarks, every rate with an interval
python tools/bench_ledger.py      # 44 changes, each up/down/flat/new/none
```

**Every report in `docs/benchmarks/` ends with "what this does not measure".** A report without that
section is incomplete, not optimistic.

## What is not tested, and what it would cost

| untested | the cost to test it |
|---|---|
| answer **correctness** by a human | ~200 labelled answers, or ~10 hours of annotation |
| the `ocr` seam | the Tesseract binary |
| the `render` seam | Playwright |
| search backends | an API key |
| 7 languages on real text | corpora in te/kn/ml/gu/pa/or/as |
| a real PowerPoint file | one file from PowerPoint |

## The order

```
1. smoke: doctor, pytest, bench.registry
2. size the test: compute n before running it
3. measure old and new on the SAME questions
4. McNemar, then the intervals, then the regression count
5. record cost beside accuracy
6. write what it does not measure
```

## The one thing that makes this plan different

**Every gate here has already rejected a real change.** Six signals were tried and four failed; two
were rejected by **significant regression**; one falsification was itself wrong. **The gates are not
theoretical — they have a track record of saying no.**
