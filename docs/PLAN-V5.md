# PLAN-V5 — the state, and what comes next

**Written after auditing every worksheet in `docs/work/`, both plans, and every commit.**
This plan starts with the state because a plan that does not say where it is standing is a wish.

---

# Part 1 — The state

## V3: complete

```
40 of 40 parts   [x] done
0 [~] partly   0 [ ] not started   0 [-] skipped
```

**Verified, not assumed.** `grep -c '| \`[x]\`' docs/work/README.md` returns **40**, and no row
carries any other marker. The register was corrected in wave 93, when fifteen parts marked `[ ]`
turned out to be done and two rows described parts nobody built.

## V4: complete, and then some

| | |
|---|---|
| planned | **8 parts** (41–48) |
| executed | **36 waves** (41–73, plus 7 export/language/padding waves) |
| tests | **1215** |
| benchmarks | **58**, every rate with a 95% interval |
| docs | 30 design · 106 work logs · 58 reports · 1 ledger |
| `main` | **`fb5a8b4`**, CI green, three checks |

**V4 overshot its own plan by 28 waves.** That is not success — it is the plan being wrong about
how much there was to do. **This plan says why, so V5 does not repeat it.**

## What the numbers are, with their intervals

| measurement | value | 95% interval |
|---|---|---|
| answer, 1,259 questions (prose) | **0.149** | [0.13, 0.17] |
| answer, 400 questions (identifiers) | **0.168** | [0.13, 0.20] |
| answer, 31 questions (verified facts) | **0.645** | [0.47, 0.79] |
| retrieval, 40 questions | **0.725** | [0.57, 0.84] |
| retrieval, scifact (outside labels) | **0.694** recall@10 | [0.65, 0.74] |
| safety, in-domain | **1.00** | [0.84, 1.00] |
| safety, held-out attacks | **0.25** | — |

**The ordering is the lesson.** The number that looks best (0.645 on 31 questions) is the one you
can trust least; **0.149 on 1,259 questions is more precise than it is.**

## Every default, with its evidence

| default | value | evidence |
|---|---|---|
| `identifier_bonus` | **0.5** | p < 0.0001; +2 of 31, b=0 |
| `year_bonus` | **1.0** | p < 0.0001 on prose; b=0, c=0 on docs |
| `semantic_selection` | `False` | rejected — changes 8 answers, nets zero, p=0.72 |
| `answer_window` | `1` | rejected — one question in forty |
| `prose_bonus` | `0.0` | rejected — fires on 92.7% |
| `proper_bonus` | `0.0` | rejected — **significant regression**, p=0.0012 |
| `answer_scorer` | `none` | rejected — **significant regression**, p=0.041 |
| `rerank.backend` | `none` | measured 0.700 vs 0.725, p=1.00 |

**Two on, six rejected. Four of the six were rejected with evidence; two with a significant
regression.** `docs/BENCHMARK-LEDGER.md` has all 44 changes.

---

# Part 2 — What is genuinely pending

**Every item below was read out of a work log or a code comment. None is invented.**

## Class A — needs material this environment cannot produce (5)

| # | item | what it needs | why it matters |
|---|---|---|---|
| **A1** | the `.pptx` reader against **real PowerPoint** | a `.pptx` made by PowerPoint | wave 113 tested against LibreOffice; PowerPoint is untested |
| **A2** | the `ocr` backend | the Tesseract binary | a seam that has never been measured |
| **A3** | the `render` backend | Playwright | a seam that has never been measured |
| **A4** | `tavily` / `brave` search | an API key | the only working search path is blocked (wave 154) |
| **A5** | the 7 new languages against **real corpora** | text in te/kn/ml/gu/pa/or/as | wave 151 proved the markers discriminate, not that detection is accurate |

## Class B — needs effort, not material (3)

| # | item | size |
|---|---|---|
| **B1** | `answer_facts` from 31 to **340 items** | ~300 verified questions; ±0.16 → ±0.05 |
| **B2** | a second documentation corpus for the identifier bonus | a second project's docs |
| **B3** | the `&` segmentation general case (`Procter & Gamble`) | needs a gazetteer or a model |

## Class C — needs a decision, not work (2)

| # | item | the decision |
|---|---|---|
| **C1** | the 63% selection loss | accept it, or pay for a domain-tuned model |
| **C2** | the answer layer's weak check | accept keyword/fact matching, or pay for human labels |

## Class D — known bugs, none open (0)

**Every bug found this session was fixed and merged.** The last four:

| wave | bug | how it was found |
|---|---|---|
| 154 | DDG reported "no results" for a block | a comment claimed it worked |
| 153 | a reranker held back "until measured" | the comment itself |
| 152 | the export needed two procedures | the doc admitted it |
| 151 | seven profiles were untested hypotheses | the work log admitted it |

**Class D being empty is the state to protect.** A plan that starts with open bugs is a plan to
catch up; this one starts level.

---

# Part 3 — The plan

## The rule V5 inherits, and the one it adds

**Inherited (V4's bar):** every part states what was measured, what it does not measure, the error
it found, and has a row and a report.

**Added (from 154 waves of finding out):**

> **A comment that says "unmeasured" is a to-do list nobody had to write.** Four waves were found
> that way and three of the four claims were wrong. **V5 reads the admissions first.**

## Phase 1 — Close Class A, one seam per part (Parts 74–78)

**Each is a measurement, not a feature.** The code already exists; what is missing is a number.

| part | seam | the deliverable |
|---|---|---|
| **74** | `ocr` | ~~recall of Tesseract text~~ — **closed as unmeasurable** (wave 167: no binary, no root) |
| **75** | `render` | ~~the same for Playwright~~ — **closed as unmeasurable** (wave 167: Chromium is SIGTRAPped on launch) |
| **76** | `tavily` / `brave` | ~~a search that returns hits~~ — **closed as unmeasurable** (wave 167: needs an API key) |
| **77** | real PowerPoint | the reader against a file the user supplies |
| **78** | the 7 languages | detection accuracy on a page of prose, not one sentence |

**The bar for these:** a seam that cannot be measured here is **closed as unmeasurable with the
reason**, not left open. **An open seam that nobody can close is worse than a closed one that says
why.**

## Phase 2 — Class B, the slow work (Parts 79–81)

| part | work | why now |
|---|---|---|
| **79** | `answer_facts` to 86 items | ±0.16 → ±0.10, the first interval narrow enough to compare |
| **80** | `answer_facts` to 340 items | ±0.05; the headline number becomes real |
| **81** | a second documentation corpus | the identifier bonus's scope tested, not just stated |

**These are slow and they are the highest-value work in the plan**, because every answer-layer
claim rests on a set that is currently ±0.16.

## Phase 3 — Class C, the decisions (Part 82)

| part | the deliverable |
|---|---|
| **82** | a written decision on the 63% loss and the weak check, with the cost of each option, **and the measurement that would settle it** |

**A decision without a measurement is a preference.** This part produces the decision *and* the
experiment that would overturn it.

## Phase 4 — The standing jobs (every part, forever)

| job | the guard that enforces it |
|---|---|
| regenerate `docs/README.md` | staleness test |
| update `docs/BENCHMARK-LEDGER.md` | `tools/bench_ledger.py --check` |
| refresh the Drive export | `tools/drive_export.py --check` |
| keep the README's test count honest | tolerance-60 test |
| every rate carries an interval | `with_intervals()` in the registry |

**Five standing jobs, five guards.** The pattern that keeps working: **a written lesson without a
check is not a check** — three of the last six waves added a guard rather than a feature, and each
found something real on its first run.

---

# Part 4 — What V5 deliberately does not do

| not doing | why |
|---|---|
| train a model | the cross-encoder was measured and lost; a bigger model is a different project |
| add a web UI | the CLI and the database are the product; a UI is a new surface to test |
| chase the answer number with more knobs | six signals tried, two worked, four failed, two significantly |
| promise a corpus we cannot reach | five hosts answer 502 from here; the plan says which |
| put the database in git | a committed database is a committed corpus |

---

# Part 5 — The order, and why

```
74 → 75 → 76 → 77 → 78     close the seams, cheapest first
79 → 80 → 81               the slow work, because every claim rests on it
82                         the decision, once the numbers are tight
```

**Phase 1 first because it is bounded**: each part either produces a number or closes the seam with
a reason, and neither can sprawl.

**Phase 2 second because it is the opposite**: unbounded effort, and the only thing that makes the
answer-layer numbers quotable.

**Phase 3 last because a decision made before the numbers are tight is a guess with a heading.**

---

# The one-line state

**V3 40/40 · V4 complete (8 planned, 36 executed) · 1215 tests · 58 benchmarks · 44 ledger rows ·
0 open bugs · 5 items blocked on material · 3 on effort · 2 on a decision.**

---

# Part 6 — The register

**Status: `[x]` done · `[~]` partly · `[ ]` not started · `[-]` closed with a reason.**

| part | what | status | where |
|---|---|---|---|
| **74** | the `ocr` seam | `[-]` **closed** — no binary, no root | [wave167](work/wave167-seam-audit.md) |
| **75** | the `render` seam | `[-]` **closed** — Chromium is SIGTRAPped on launch | [wave167](work/wave167-seam-audit.md) |
| **76** | search backends | `[-]` **closed** — needs an API key | [wave167](work/wave167-seam-audit.md) |
| **77** | real PowerPoint | `[ ]` **open** — needs one `.pptx` from the user | — |
| **78** | the 7 languages | `[ ]` **open** — needs text in those languages | — |
| **79** | `answer_facts` to 86 | `[x]` **done** — **86 items, ±0.103, 0.465 [0.363, 0.570]** | [wave173](work/wave173-part79-done.md) |
| **80** | `answer_facts` to 340 | `[~]` **partly, and re-scoped** — 110 items, ±0.091; **per-document reporting beats more pooled items** | [wave174](work/wave174-part80.md) |
| **81** | a second documentation corpus | `[ ]` not started | — |
| **82** | the decision on the selection loss | `[x]` **done** — accept, then chunking, then a GPU | [DECISION.md](../DECISION.md) |

**3 closed with a reason · 2 open on user material · 4 not started.**

**Why three are `[-]` and not `[ ]`:** PLAN-V5's own bar says *"a seam that cannot be measured here is
closed as unmeasurable with the reason, not left open."* **An open seam nobody can close is worse than
a closed one that says why** — it looks like work in progress when it is a wall.

**And the training arc (waves 157–164) pre-empted parts 79–82 in one respect:** it built the pairs
(3,800 hard rows) and ran the five gates against two candidates. **The gates exist and have rejected
things; the questions do not exist.** That is why 79 and 80 are still `[ ]` — they need hand-written
items, not code.
