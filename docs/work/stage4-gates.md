# Stage 4 — the five gates, and the candidate they reject

**Wave 161 · `docs/work/stage4-gates.md`**

## The candidate

Wave 160 found **IDF-weighted overlap beats raw overlap**: 0.225 → 0.290 on 200 questions. It was
**+13 questions**, and that wave said plainly:

> **Significance is not claimed — 13 of 200 has not been through McNemar.**

**This wave ran the gates.**

## Gate by gate

**257 questions where the positive is inside retrieval's top 20** — the questions that can be ranked
at all. (The other 143 of 400 have no positive in the window; no ranker can help them.)

| gate | requirement | result | verdict |
|---|---|---|---|
| **1. paired test** | p < 0.05 | **p = 0.076** | **FAIL** |
| **2. intervals** | non-overlapping | cosine [0.311, 0.428] · idf **[0.385, 0.506]** | **FAIL** — they overlap |
| **3. regressions** | b = 0 | **b = 42** | **FAIL** |
| **4. cost** | recorded | same embedding, one extra pass over terms | **PASS** |
| **5. scope** | stated | 257 questions, `docs/` only, identifier set | **PASS** |

**Three of five gates fail. The candidate is rejected.**

## The numbers, in full

| ranker | recall@5 | 95% interval |
|---|---|---|
| cosine | **0.370** | [0.311, 0.428] |
| **IDF overlap** | **0.444** | **[0.385, 0.506]** |

**+0.074 — 19 questions of 257. Fixed 61, broke 42.**

## Why gate 3 is the one that matters here

**61 fixed against 42 broken is a net gain of 19, and 42 questions got worse.**

That is the definition of a trade. **Wave 51's semantic selection fixed 4 and broke 4 — this fixes
more and breaks more.** A component that helps 24% of questions and hurts 16% is not an improvement
unless the net is real, and p = 0.076 says the net is not established.

## What would change the verdict

| lever | what it buys |
|---|---|
| **more questions** | at n = 257 the interval is 0.117 wide; **1,496 questions for ±5 points** |
| **a hybrid** — IDF only as a tiebreak | fewer regressions, smaller gain |
| **a gate on the regression set** — apply IDF only when cosine is close | **b could reach 0** |

**The third is the interesting one.** Gate 3 exists to force this: **a change that only fires on
near-ties cannot break a clear win.** That is a design, not a measurement, and it is the next thing
to try.

## What this does not do

| limitation | why |
|---|---|
| prove IDF overlap is useless | **p = 0.076 is close**; it may be real and underpowered |
| test the tiebreak design | not built |
| measure cost precisely | "same embedding, one extra pass" is a description, not a number |
| test on a second corpus | `docs/` only |

**The first row is the honest reading: this is a rejection at n = 257, not a refutation.** Wave 62
learned that lesson the hard way — a rule was declared false at 400 items and held at 1,259.

## Checklist

- [x] **all five gates run**, with the result for each
- [x] **gate 1: p = 0.076 — fail**, and the number is quoted not rounded away
- [x] **gate 2: intervals overlap** — 0.385 < 0.428
- [x] **gate 3: b = 42 regressions** — the gate that catches trades
- [x] **the verdict: rejected**, three of five
- [x] **the honest reading: a rejection at n = 257, not a refutation** — p = 0.076 is close
- [x] **the next design named**: apply IDF only on near-ties, so b can reach 0
