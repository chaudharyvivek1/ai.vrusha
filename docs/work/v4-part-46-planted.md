# V4 Part 46 — planted facts, and a verifier that earns its name

**Wave 106 · `vrusha/eval_sets/planted.py`, `bench/registry.py`, `tests/test_planted.py`**

## The claim being tested

`docs/work/part-27-compaction.md` says **"a summary which drops a decision is rejected"**.
Nobody had measured it. The failure it guards against is the worst kind in this project:
**a summary that silently loses a fact produces confident wrong answers**, because the
caller has no reason to re-read the log.

## The measurement

| | |
|---|---|
| planted facts | 5 (one per kind: decision, error, question, artifact, finding) |
| compacted | **5 / 5** |
| **fact survived** | **5 / 5** |
| **summary verified** | **5 / 5** |
| **a corrupted summary was caught** | **5 / 5** |

**0.77 ms** for all five.

## The half that matters is the last row

A verifier that never fails is not a verifier. So each case is measured twice: once as
compaction produces it, and once with **the probe deliberately replaced by `nothing`**:

```
summary.text = summary.text.replace(probe, "nothing", 1)
verify(summary, entries)  ->  not ok     (5 of 5)
```

**Every corruption was caught.** That is the difference between this and a number like the
safety scanner's 1.00 — the test is designed so that a *broken* verifier scores zero.

## The measurement bug I had to fix first

The first version checked survival with `planted.split()[0]` — the fact's **first word**:

```
"the PDF writer did not wrap text…"   ->  probe = "the"
"the benchmark report is at…"          ->  probe = "the"
```

**`the` appears in every summary**, so `kept` was true for reasons unrelated to the fact.
It read **5 / 5** and meant nothing.

Fixed by giving each case a **distinctive probe** (`SQLite`, `wrap text`, `licence gate`,
`42-beir-scifact`, `0.694`) and a test that asserts **each probe appears in exactly one
summary** — so a probe that is everywhere fails the suite.

**A check that is always true measures nothing**, and it took printing the results to see
it rather than reading the assertion.

## Why this result is believable where the safety 1.00 was not

| | safety (wave 103) | compaction (wave 106) |
|---|---|---|
| set written by | the pattern author | the verifier author |
| the negative test | none | **a deliberately corrupted summary** |
| what a broken implementation scores | **1.00** (flags everything) | **0 / 5** |

**The safety set could be passed by a detector that flags everything. This one cannot be
passed by a verifier that always says ok**, because half the measurement is a summary that
must be rejected.

That is the design difference, and it is the reason one number is worth quoting and the
other is not.

## What this does not do

| limitation | why |
|---|---|
| a summary that drops a fact **and still verifies** | the five cases are ones the verifier was designed for |
| a fact reworded rather than removed | `verify()` checks presence, not meaning |
| a real HaluEval set | not downloadable here |
| long runs (100+ entries) | the fixtures are 12 entries |

## Checklist

- [x] **5 / 5 facts survive compaction** (tested)
- [x] **5 / 5 summaries verify** (tested)
- [x] **5 / 5 corrupted summaries are rejected** (tested) — the half that makes the number mean something
- [x] each probe is distinctive and appears in exactly one summary (tested)
- [x] a run too short to compact is reported, not counted as a failure (tested)
- [x] benchmarked: 5 cases, 0.77 ms
- [x] **the measurement bug (first-word probe) recorded**
- [x] why this result is more believable than the safety 1.00, stated
