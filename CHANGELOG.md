# Changelog

Every change that landed on `main`, in the order it landed, with what it did and
what it cost. Waves 1–5 predate this file; they are the harvest, address, passes,
gate and model layers the rest builds on.

Format: **what changed** · **new files** · **the bug the tests or the demo found**.

---

## Wave 177 — Part 82: the decision · PR #175

- `docs/DECISION.md` — the decision, its reasoning, and what would overturn it

**The question: the answer layer is 0.408 [0.339, 0.521] against a retrieval ceiling of 0.806, and
composition throws away half of what retrieval delivers.**

**The decision: do A now, C next, B only when a GPU is available.**

| option | cost | expected effect |
|---|---|---|
| **A. Accept the loss** | none | 0.408 stays; the claim stays honest |
| **B. Train a cross-encoder** | hours of GPU time | unknown; the only untested direction |
| **C. Fix chunking for endpoint-heavy documents** | days | `AGENTS.md` 0.500 → ? |

**A is not giving up — it is refusing to publish a number the system does not earn.** The pooled 0.408
is now stated with an interval, per document, with the two failure modes named. **That is a more useful
artefact than a 0.45 produced by a signal that regresses 42 questions.**

**C is cheaper than B and targets a measured defect.** `AGENTS.md` retrieves at 0.500 because twelve
endpoints share one page of vocabulary; **chunking by endpoint is bounded and measurable on the same 12
items immediately.**

**B is the right eventual answer and the wrong next one** — it needs **> 300 seconds of CPU per run**,
and everything else it needs is built: the 3,800 pairs and the five gates.

**And the page corrects the record: the README and `ANSWER-SELECTION.md` still say 0.63 selection loss.
Wave 176 measures 0.398 pooled.** The 0.63 came from the old 15-item set measured over the whole corpus.

**What would overturn it is stated per condition — and the last one keeps it honest: a heuristic that
beats 0.408 with b = 0 and p < 0.05 wins, whatever the page says.**

---

## Wave 176 — two failure modes, in different documents · PR #174

- `docs/work/wave176-two-failure-modes.md` — measurement only

| document | n | ceiling | answer | **loss** |
|---|---|---|---|---|
| `OPERATIONS.md` | 9 | 1.000 | 0.667 | 0.333 |
| `PASSES.md` | 8 | 1.000 | 0.625 | 0.375 |
| **`ADDRESS.md`** | 27 | **0.926** | 0.407 | **0.519** |
| `ARCHITECTURE.md` | 8 | 0.875 | 0.500 | 0.375 |
| `ANN.md` | 9 | 0.778 | 0.556 | **0.222** |
| **`MODEL.md`** | 17 | 0.765 | 0.294 | **0.471** |
| `EXTRACT.md` | 13 | 0.615 | 0.385 | **0.231** |
| **`AGENTS.md`** | 12 | **0.500** | **0.083** | 0.417 |

**Pooled: ceiling 0.806, answer 0.408, loss 0.398.**

**Finding 1 — the loss does not track the ceiling.** `ADDRESS.md` has the best retrieval (0.926) and the
worst loss (0.519); `AGENTS.md` has the worst retrieval (0.500) and a middling loss (0.417).
**Retrieval quality does not predict composition quality.**

**Finding 2 — `ADDRESS.md` localises wave 50's 0.63 selection loss.** The fact is in the retrieved
passage 25 times of 27, and the composed answer contains it 11 times. **14 of the 110 misses are here,
and they are composition failures, not retrieval failures.**

**Finding 3 — two documents, two different fixes.** `ADDRESS.md` needs better selection; `AGENTS.md`
needs better retrieval. **A pooled number cannot say that.**

**And the measurement error this wave made and caught: the first run reported 0.000 for every document
because `result.answer` does not exist — the field is `result.text`.** A table of zeros is a broken
instrument, not a finding. **Third time this session a measurement error nearly shipped.**

---

## Wave 175 — per document: the spread is in retrieval, and it is enormous · PR #173

- `docs/work/wave175-per-document.md` — measurement only, no code change

**Wave 174 inferred a corpus effect from the order items were written in. This wave measures it.**

**But the first attempt measured the wrong thing, and the difference matters:**

| quantity | what it asks | pooled |
|---|---|---|
| **retrieval ceiling** | is the fact in *any* top-20 passage? | **0.800** |
| **answer accuracy** | does the *composed answer* contain it? | **0.427** |

**This wave measured the ceiling — not the answer accuracy. 0.800 against 0.427 is the same gap wave 50
called selection loss.**

**The ceiling, by document:**

| document | n | ceiling |
|---|---|---|
| `PASSES.md` | 8 | **1.000** |
| `OPERATIONS.md` | 9 | **1.000** |
| `ADDRESS.md` | 27 | **0.926** |
| `ANN.md` | 9 | 0.778 |
| `MODEL.md` | 17 | 0.765 |
| `EXTRACT.md` | 13 | 0.615 |
| `AGENTS.md` | 12 | **0.500** |

**The spread is 1.000 to 0.500 — larger than wave 174 guessed.** It inferred the accuracy tracked the
document; the *ceiling* tracks it far more sharply.

**The two worst documents share a property:** `AGENTS.md` describes twelve HTTP endpoints in one line
each, so a question about one retrieves all twelve; `EXTRACT.md` describes flags that share vocabulary
(`--apply`, `--refetch`). **`ADDRESS.md` at 0.926 has a distinct formula or constant per fact.**

**So 0.427 [0.339, 0.521] is an average of two different systems** — retrieval that works (0.93–1.00) and
retrieval that struggles (0.50–0.62). **A per-document table says where to work; the pooled number says
only that the average is mediocre.**

**The gap this leaves: the ceiling is 0.800 and the answer accuracy 0.427, so composition loses 47% of
what retrieval delivers — per document unknown.**

---

## Wave 174 — Part 80: 110 items, and the falls are a corpus effect · PR #172

- `vrusha/eval_sets/answers.py` — **86 → 110 items**

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 |
| wave 171 | 69 | 0.507 | [0.392, 0.622] | 0.230 |
| wave 173 | 86 | 0.465 | [0.363, 0.570] | 0.206 |
| **wave 174** | **110** | **0.427** | **[0.339, 0.521]** | **0.182** |

**Six falls in seven samples. Part 80 needs 340 for ±0.05; this is 110 and ±0.091.**

**But the falls are not a convergence — they are a corpus effect.** Each batch was drawn from a
different document, and the documents are not equally hard:

| wave | items drawn from | accuracy after |
|---|---|---|
| 71–146 | `ADDRESS.md` — addresses, distances, constants | **0.733 → 0.645** |
| 169 | `ANN.md`, `BENCHMARKS.md` | **0.578** |
| 170–171 | `EXTRACT.md`, `ADDRESS.md` | **0.509 → 0.507** |
| 173 | `MODEL.md` — checkpoints, torch arguments | **0.465** |
| **174** | `AGENTS.md`, `PASSES.md` — HTTP endpoints, registry rows | **0.427** |

**The accuracy tracks the document, not the sample size.** `ADDRESS.md` describes a component that is
mostly a formula and a constant — a question about it names the answer. `AGENTS.md` describes an HTTP
surface where the answer is one endpoint among fifteen.

**The honest statement: on 110 verified facts drawn from nine design documents the system answers
0.427 [0.339, 0.521] — and the spread across documents is larger than the interval.**

**So Part 80 should not add 230 more items of the same kind.** That narrows the interval on an average
of unlike things. **It should report per document** — 10–15 items from each of nine documents, with an
interval for each — which answers *"where does the system work"* rather than *"what is its average"*.

**And the per-document claim is an inference from the order items were written in, not a measurement.**
A later wave should measure it directly.

---

## Wave 173 — Part 79 complete: 86 items, ±0.10, and the convergence that was not one · PR #171

- `vrusha/eval_sets/answers.py` — **69 → 86 items, Part 79's target**

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 |
| wave 171 | 69 | 0.507 | [0.392, 0.622] | 0.230 |
| **wave 173** | **86** | **0.465** | **[0.363, 0.570]** | **0.206** |

**Part 79's target was 86 items for ±0.10. This is 86 items and ±0.103.**

**And the convergence wave 171 reported was premature — wave 171 said so itself: *"likely — one flat
sample, not proof."* It was not proof.** Adding 17 items from `MODEL.md` moved the number **0.507 →
0.465**, a fall of **0.042** — larger than the 0.002 that looked like a plateau.

**Five falls in six samples, from 0.733 to 0.465 — every step from adding items, none from changing
code.**

**What Part 79 buys: the interval, ±0.103, which is what the part was for. What it costs: the number,
down from 0.733 to 0.465.** The system is weaker than any earlier sample suggested, **and the estimate
is now tight enough to say so.**

**And this wave does not call 0.465 a floor** — that was wave 171's error, and repeating it would be
the same mistake one sample later.

---

## Wave 172 — every document corrected to the converged number · PR #170

- `README.md`, `docs/ANSWER-SELECTION.md`, `docs/training/MEASUREMENTS.md`,
  `docs/training/PLAN-TRAIN.md` — **corrected to 0.507 [0.392, 0.622]**
- `tests/test_converged_number.py` — 4 tests

**Four documents still quoted the biased samples after wave 171 converged the set.** The 0.733 that led
the README for a hundred waves was **fifteen easy items**; 0.645 was a 31-item sample of the same
kind; 0.667 was the 15-item set before that.

**All four now lead with the converged number, and `MEASUREMENTS.md` carries the whole series so the
mistake cannot be repeated quietly:**

| items | accuracy |
|---|---|
| 15 | 0.733 |
| 31 | 0.645 |
| 45 | 0.578 |
| 57 | 0.509 |
| **69** | **0.507** |

**And `PLAN-TRAIN.md` now says what a trained selector should be judged against: 0.507 on the verified
fact set, not the 0.645 the plan was written with.**

**Four tests hold the line** — the converged number present in every document, **0.733 allowed only on
a line that explains what it was**, the full series recorded, and the reason for the fall stated.

---

## Wave 171 — Part 79 (cont.): 69 items, and the number stops falling · PR #169

- `vrusha/eval_sets/answers.py` — **57 → 69 items**

| | items | accuracy | 95% interval | width | change |
|---|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 | — |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 | −0.088 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 | −0.067 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 | −0.069 |
| **wave 171** | **69** | **0.507** | **[0.392, 0.622]** | **0.230** | **−0.002** |

**Four drops, then a flat.**

**Wave 170's own limit was: *"this wave cannot say where the number stops."* Now it has.**
**0.509 → 0.507 is a change of one half of one question** — 35 correct of 69 against 29 of 57. **The
series has levelled off at approximately 0.51.**

**The headline, corrected: the README carried 0.733 for over a hundred waves. The converged number is
0.507 [0.39, 0.62] — a fall of 0.226, and every step of it came from adding items, not from changing
code.** No regression caused it. **The set was measuring itself.**

**The curve's shape is explained by the bias:** steep while easy items remained, flat once they ran out.

**And the deepest limit, stated: a set written by one author from one corpus, about a system that
author built, will converge — on that author's blind spot as much as on the truth.**

---

## Wave 170 — Part 79 (cont.): 57 items, and the number that keeps falling · PR #168

- `vrusha/eval_sets/answers.py` — **45 → 57 items**

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| **wave 170** | **57** | **0.509** | **[0.383, 0.634]** | **0.251** |

**Four samples, four drops, no sign of levelling off:**

```
15 items   0.733
31 items   0.645
45 items   0.578
57 items   0.509
```

**That is not noise — it is a systematic bias, and it has a name: the items written first are the
easiest.** They are the ones that come to mind, which means the ones a person already knows the system
answers. **Every item added afterwards is drawn from the harder remainder.**

**`0.733` led the README for over a hundred waves.** It was the *first fifteen items*, measured before
anyone had written a hard one. **The 0.733 was never wrong as a measurement of those fifteen items —
it was wrong as a measurement of the system**, and the difference is exactly what an interval is for.

**The honest limit: this wave cannot say where the number stops.** It can only say it has not stopped
yet — 57 of the 86 Part 79 needs.

---

## Wave 169 — Part 79: the fact set grows to 45, and a guard that counted decimals · PR #167

- `vrusha/eval_sets/answers.py` — **31 → 45 items**
- `tests/test_answer_facts.py` — a real bug in the minority guard fixed

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | 0.733 | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| **wave 169** | **45** | **0.578** | **[0.433, 0.710]** | **0.277** |

**The interval narrowed by 0.042.** Part 79 needs 86 items for ±0.10; this is 45.

**The accuracy fell again (0.645 → 0.578)** — the new items are from harder documents. **This is the
third time a bigger set produced a lower number** (waves 55, 146, 169), and the lesson is the same:
**the first sample of any set is biased high, because the items written first are the ones that come to
mind most easily — and those are the easiest.**

**Two guards fired. One was right, one was wrong:**

- **The fact-exists guard caught three items** whose facts are not in the document named — **the same
  guard as wave 129**, still working.
- **The minority guard counted decimals as identifiers.** Its rule was `"." in fact`, and `0.675` has a
  dot. **A decimal is not an identifier**: `0.675` is a number, `ann.mode` is a setting, and the
  difference is whether there is a letter after it.

**The guard was right to fire — the set had genuinely drifted — but it was also over-counting, which
made the drift look worse than it was.** Both were true at once.

---

## Wave 168 — PLAN-V5 gets a register · PR #166

- `docs/PLAN-V5.md` — **Part 6, the register**: nine parts, each with a status and a reason
- `tests/test_plan_v5_register.py` — 5 tests

**V3 had `docs/work/README.md` with 40 rows and a status for each. V4 did not.** V5's parts 74–82
existed only as prose — **nobody could see progress without reading the whole plan.**

| part | what | status |
|---|---|---|
| **74** | the `ocr` seam | `[-]` **closed** — no binary, no root |
| **75** | the `render` seam | `[-]` **closed** — Chromium is SIGTRAPped on launch |
| **76** | search backends | `[-]` **closed** — needs an API key |
| **77** | real PowerPoint | `[ ]` **open** — needs one `.pptx` |
| **78** | the 7 languages | `[ ]` **open** — needs text in those languages |
| **79–82** | the slow work and the decision | `[ ]` not started |

**3 closed with a reason · 2 open on user material · 4 not started.**

**Why three are `[-]` and not `[ ]`:** PLAN-V5's own bar says a seam that cannot be measured here is
**closed as unmeasurable with the reason, not left open**. **An open seam nobody can close is worse
than a closed one that says why** — it looks like work in progress when it is a wall.

**And the register records that the training arc pre-empted part of 79–82:** it built the pairs and ran
the gates, so **the gates exist and have rejected things; the questions do not exist.**

**Five tests** assert the register exists, lists every part from 74 to 82, gives every row a status
marker, gives every `[-]` a reason phrase, and explains why closed is not open.

---

## Wave 167 — re-testing the five blocked seams · PR #165

- `docs/work/wave167-seam-audit.md` — all five re-tested
- `docs/PLAN-V5.md` — three of the five closed as unmeasurable, with the reason

**PLAN-V5 Phase 1 said five seams were blocked on material. Assumptions age — this wave re-tested all
five.**

| seam | was | **now** |
|---|---|---|
| `ocr` | no binary | **still blocked** — no binary, no root |
| `render` | not installed | **the wall moved, and is now precisely located** |
| search | blocked | **still blocked** — a challenge page |
| `scifact` | reachable | **reachable (200)** |
| torch | not installed | **importable** |

**The wall that moved: `render`.** Playwright installs and **Chromium downloads — 125.7 MB** — and then
the browser cannot start:

```
TargetClosedError: BrowserType.launch: <process did exit: signal=SIGTRAP>
```

**`--no-sandbox` is already passed.** SIGTRAP on launch is the signature of a seccomp filter refusing a
syscall the browser needs. **The blocker is not the install and not the download — a Chromium process
cannot run in this sandbox at all.**

**Why that is an improvement even though the seam is still blocked:** *"Playwright is not installed"*
is a note; *"it installs, Chromium downloads 125.7 MB, and the browser is SIGTRAPped on launch"* is a
diagnosis. **A blocked seam that says why is worth more than one that says what.**

**Three of the five are now closable with a reason** — `ocr`, `render`, search — instead of waiting for
material that will never arrive here. **That is what PLAN-V5's own bar asks for.**

---

## Wave 166 — the benchmark ledger caught up with ten waves · PR #164

- `tools/ledger_data.py` — **ten rows added** (156–165)
- `docs/work/wave156-…`, `wave164-…`, `wave165-…` — three work logs the guard demanded
- `docs/BENCHMARK-LEDGER.md` — regenerated

**The ledger — the file that answers "is the benchmark improving or decreasing" — had stopped at wave
155.** Ten waves of training work were missing from it.

**What the ten rows say, and the pattern is the point:**

| wave | change | direction |
|---|---|---|
| 156 | the training folder | **new** — data that did not exist |
| 157 | the tokenizer backend | **up** — a silent fallback fixed, 280 s → 0.3 s |
| 158 | the training pairs | **new** — 3,800 hard rows |
| 159 | a trained reranker | flat — +2 of 200 |
| 160 | IDF overlap | up — 0.225 → 0.290, **but a leaked 0.620 came first** |
| 161 | IDF through the gates | **down** — p = 0.076, b = 42, rejected |
| 162 | IDF as a tiebreak | flat — b 42 → 5, gain → 0 |
| 163 | gating on confidence | **none** — it cannot work |
| 164 | the training record | **new** |
| 165 | the synthesis updated | **none** — but the rule gained a condition |

**One `UP` that survived, one `DOWN` that was a trade, three `new`, three `flat`, two `none`.**
**Seven waves of training produced no improvement, and the ledger says so in the same format as every
wave before it.**

**And the work-log guard fired on the first attempt** — `test_every_change_has_a_work_log` refused
three rows for work nobody could read. **A ledger row without a log is a claim without a source.**

---

## Wave 165 — the synthesis page now reflects the arc that tested it · PR #163

- `docs/ANSWER-SELECTION.md` — the training findings added, and a fourth condition
- `tests/test_answer_selection_doc.py` — 4 more tests

**Wave 138 wrote `ANSWER-SELECTION.md` as the synthesis of fifteen waves. Waves 157–164 then tested
its claims — and the page still described the state before the tests.**

**A synthesis that ignores the tests of its own claims is a snapshot, not a synthesis.**

**What the page now carries:**

| finding | the number |
|---|---|
| **IDF overlap beats raw overlap** | 0.370 → 0.444, but **b = 42** and p = 0.076 — **rejected by the gates** |
| **restricted to near-ties** | b 42 → **5**, gain **+0.074 → −0.004** — safe and useless |
| **gating on confidence cannot work** | **0.376 / 0.274 / 0.460** — errors in every band |
| **a leaked feature produced 0.620** | it was `fact in text` — **the label**, caught by a weight of 4.177 |

**And the page's rule gains a fourth condition it did not have:**

> **A second lexical signal has nowhere to fire.** The errors are diffuse across confidence bands, so
> no gate can put a signal where they are. **A model that scores every candidate does not need a gate.**

**Four tests assert the page links the record, states the fourth condition, records the rejection, and
records the leaked feature** — so the synthesis cannot drift from the work that tested it.

---

## Wave 164 — the training record, on one page · PR #162

- `docs/training/TRAINING-RESULTS.md` — seven stages, four findings, one next step

**The first honest sentence of the page: nothing in the record beat the target.**

```
current:  0.149  [0.13, 0.17]   on 1,259 questions
to beat:  > 0.17                with a non-overlapping interval
```

**The four findings:**

1. **A fake result was caught before it shipped.** Stage 3b produced 0.225 → 0.620; the feature was
   `fact in text`, which is the label. **The tell was a weight of 4.177 on one feature and ~0.01 on
   every other** — visible before anyone checks the accuracy.
2. **The second signal fails where the first one does.** IDF reranking everything: +0.074. Restricted
   to near-ties: +0.00. **Restricting removed 88% of the damage and 100% of the benefit.**
3. **A signal can be made safe by restricting where it fires; not useful.** b 42 → 5, gain → zero.
4. **Gating cannot work, because the errors are diffuse.** Cosine is right **38% of the time where it
   is least confident**; the three bands are 0.376 / 0.274 / 0.460.

**The one next step: a model that scores every candidate does not need a gate.** A cross-encoder is the
only direction the record leaves open — and it needs **more than 300 seconds of CPU per run**, which
is the one thing this environment does not have. **The pairs and the gates are already built.**

**And the record states what it does not claim: every cheap version of the model idea has been tried
and failed; the expensive one has not been tried.**

---

## Wave 163 — Stage 6: where the errors live, and why gating cannot find them · PR #161

- `docs/work/stage6-confidence.md`

**Wave 162 closed with the last open question: a signal that fires where cosine is *confident*.**
Before building one, this wave measured whether confidence predicts correctness at all.

**256 questions, split into thirds by cosine margin:**

| cosine confidence band | n | accuracy |
|---|---|---|
| **low** (bottom third) | 85 | **0.376** |
| **middle third** | 84 | **0.274** |
| **high** (top third) | 87 | **0.460** |

**Mean margin: 0.0650 when correct, 0.0594 when wrong — a 9% difference.**

**Confidence is weakly predictive and not monotonic.** High beats low, as expected — **but the middle
band is the worst (0.274), and the low band is still 0.376.** Errors are spread across all three bands:
**62%, 73% and 54% wrong.**

**So gating cannot work:**

> **A signal gated on low confidence would touch 85 questions where cosine is already right 38% of the
> time. Confidence does not isolate the errors, so no gate can put a second signal where they are.**

**The three gating strategies, all now measured:**

| strategy | result |
|---|---|
| rerank everywhere (161) | +0.074, **b = 42** — a trade, rejected |
| rerank near-ties (162) | b = 5, **+0.00** — safe and useless |
| rerank by confidence (163) | **cannot work** — errors in every band |

**The real conclusion of the training arc: gating fails because the errors are diffuse. A model that
scores every candidate does not need a gate.**

**And a real unexplained result is recorded rather than smoothed: the middle band being worst is not
something this wave accounts for.**

---

## Wave 162 — Stage 5: the tiebreak, and the conclusion it forces · PR #160

- `docs/work/stage5-tiebreak.md`

**Gate 3 rejected IDF overlap with b = 42, and named the fix: apply IDF only on near-ties, so `b`
can reach 0.** This wave built it — cosine orders the passages, and within any group whose cosine is
within 5% of the group's best, IDF reorders.

| ranker | recall@5 | b | c | p |
|---|---|---|---|---|
| cosine | **0.370** | — | — | — |
| **IDF full rerank** (wave 161) | 0.444 | **42** | 61 | 0.076 |
| **IDF tiebreak** | **0.366** | **5** | 4 | 1.00 |

**The design worked exactly as intended — b fell from 42 to 5 — and the gain fell with it.**
**+0.074 became −0.004.**

**The sharpest result of this arc:**

> **Restricting IDF to near-ties removed 88% of the damage and 100% of the benefit.** IDF's signal is
> in the questions where it *disagrees* with cosine — and those are the same questions where it is
> wrong as often as right.

**Where cosine is uncertain, IDF is also uncertain. The two signals do not complement each other;
they fail on the same questions.**

**A signal can be made safe by restricting where it fires. It cannot be made useful that way.**

**The next question this points at: a signal that fires where cosine is *confident* — the opposite of
a tiebreak. Nobody has tested whether one exists.**

---

## Wave 161 — Stage 4: the five gates, and the candidate they reject · PR #159

- `docs/work/stage4-gates.md`

**Wave 160 found IDF-weighted overlap beats raw overlap — +13 of 200 — and said plainly that
significance was not claimed. This wave ran the gates.**

**257 questions where the positive is inside retrieval's top 20:**

| gate | requirement | result | verdict |
|---|---|---|---|
| **1. paired test** | p < 0.05 | **p = 0.076** | **FAIL** |
| **2. intervals** | non-overlapping | cosine [0.311,0.428] · idf **[0.385,0.506]** | **FAIL** |
| **3. regressions** | b = 0 | **b = 42** | **FAIL** |
| **4. cost** | recorded | one extra pass over terms | **PASS** |
| **5. scope** | stated | 257 questions, `docs/` only | **PASS** |

| ranker | recall@5 | 95% interval |
|---|---|---|
| cosine | **0.370** | [0.311, 0.428] |
| **IDF overlap** | **0.444** | **[0.385, 0.506]** |

**+0.074 — 19 questions of 257. Fixed 61, broke 42. Three of five gates fail; the candidate is
rejected.**

**Gate 3 is the one that matters here:** 61 fixed against 42 broken is a trade, not an improvement,
unless the net is real — and p = 0.076 says it is not established.

**What would change the verdict: more questions (1,496 for ±5 points), or a design change — apply
IDF only on near-ties, so `b` can reach 0.** Gate 3 exists to force that: **a change that only fires
on near-ties cannot break a clear win.**

**The honest reading: a rejection at n = 257, not a refutation.** Wave 62 learned that lesson the hard
way — a rule was declared false at 400 items and held at 1,259.

---

## Wave 160 — Stage 3b: the leakage I nearly shipped · PR #158

- `docs/work/stage3b-leakage.md`

**Stage 3 said its four features carried no signal, and that this ruled out *those features*, not the
idea of learning.** So this wave added two better ones — IDF-weighted overlap, and "does the passage
contain the fact".

**The result looked spectacular: 0.225 → 0.620, +0.395.**

**It was leakage.** `has_fact` is `fact in text` — **which is exactly the label.** The model had been
handed the answer.

**The tell, visible in the weights before anyone checks the accuracy:**

```
weights [cos, raw_overlap, idf_overlap, has_fact, length]
        [0.004, -0.012, -0.009, 4.177, 0.052]
```

**A weight of 4.177 on one feature and ~0.01 on every other. A real signal spreads; a leaked one
dominates and the rest go to zero.**

**The clean result:**

| ranker | recall@5 | vs cosine |
|---|---|---|
| **cosine only** | **0.225** | — |
| **IDF overlap alone** | **0.290** | **+0.065** |
| learned (4 clean features) | 0.260 | +0.035 |

**IDF-weighted overlap alone beats cosine by 13 questions of 200 — and beats the learned
combination.** Raw overlap failed because it measures frequency (`the` counts as much as
`http.rate_per_host`); IDF measures rarity, which is the signal.

**And the learned model is worse than its best feature** because `length` gets the largest weight
(0.493) — a spurious correlation fitted on 200 training questions.

**The actionable change: prefer IDF-weighted overlap over raw overlap in the answer selector.**
Significance is **not** claimed — 13 of 200 has not been through McNemar.

---

## Wave 159 — Stage 3: a trained reranker, and the weights that explain the null · PR #157

- `docs/work/stage3-trained-reranker.md`, `tests/test_stage3_reranker.py` — 4 tests

**A full cross-encoder will not train inside a 300-second CPU call.** That is a budget fact, not a
judgement. **What does fit: a learned reranker over the features the pipeline already computes** — and
it answers the question Stage 2 left open: *do the pairs carry learnable signal?*

**8,000 rows from 400 identifier questions × 20 passages, 464 positives, split by question.**

| ranker | recall@5 |
|---|---|
| **cosine only** | **0.225** |
| **learned** | **0.235** |

**Two questions out of two hundred. That is noise.**

**The weights are the finding:**

```
cosine          +0.051     <- almost zero: the embedder barely separates
word overlap    -1.171     <- NEGATIVE: the model learned to distrust it
is-identifier   -0.497
length          -0.175
```

**Word overlap is anti-predictive** — identifier questions share vocabulary with *many* passages, so
high overlap means "generic", not "relevant". **And the cosine weight of 0.051 says the feature that
should carry the signal carries almost none.**

**The pairs are real. The features are weak.** A model given weak features learns weak weights.

**The honest limit: this rules out these four features, not the idea of learning.**

---

## Wave 158 — Stage 2: the training pairs, and the ceiling · PR #156

- `vrusha/eval_sets/pairs.py` — pairs with free negatives, and the ceiling
- `tests/test_pairs.py` — 5 tests

**A cross-encoder does not need answer labels — it needs rankings, and the negatives are free.** They
are whatever retrieval already returned and got wrong.

**The measurement that matters more than the file: how often is the positive inside retrieval's
window?** That is the ceiling a cross-encoder trained on these pairs could reach.

| set | questions | pairs | **ceiling** | **training rows** |
|---|---|---|---|---|
| **prose_facts** | 1,259 | **1,256** | **0.998** | **23,864** |
| **identifiers** | 400 | **200** | **0.500** | 3,800 |

**23,864 rows exist. `PLAN-TRAIN.md` estimated ~30,000 — the estimate was close.**

**The ceiling cuts both ways. The prose set's 0.998 sounds excellent and is a problem:**

> **A set where the positive is always in the window has no hard negatives.** A cross-encoder trained
> on it learns to separate the right passage from passages that were never close — the easy part.

**The identifier set's 0.500** means half its questions cannot train anything, but the half that can
are genuinely hard.

**So the recommendation changes: train on the identifier set's 3,800 hard rows first, not the prose
set's 23,864 easy ones. Volume is not the same as difficulty.**

**And the prose ceiling is a corpus-size artefact** — 38 documents, window of 20, so the window covers
most of the corpus. At 10⁵ chunks it would be far lower.

**A real defect, stated:** adjacent chunks from one document are near-duplicates, and a cross-encoder
can score them all highly. **A difficulty filter is the next refinement.**

---

## Wave 157 — Stage 1: the tokenizer, and the silent fallback · PR #155

- `vrusha/tokens/bpe.py` — an unknown backend name raises, with a message that names the confusion
- `tests/test_tokenizer_backend.py` — 5 tests

**Found while starting Stage 1 of `PLAN-TRAIN.md`: `train_tokenizer(backend="tokenizers")` returned a
`pure` tokenizer without a word.**

The backend is called **`hf`**; `tokenizers` is the *package* name. An unknown name fell through the
`if chosen == "hf"` check straight to the pure-Python trainer. **Two timeouts before anyone looked** —
290 s on 1.4 MB, then 280 s on 400 KB.

**The fix:** an unknown backend now fails, and the message names the confusion —
*"the backend is 'hf', not the package name 'tokenizers'"*. **A wrong name should fail, not quietly
do the slow thing.**

| | pure (the silent fallback) | **hf (the right one)** |
|---|---|---|
| 200 KB | timed out at 280 s | **0.3 s** |
| 691 KB, 4 genres, 8,192 vocab | — | **4.0 s** |

**Stage 1 measured — fertility per genre, threshold ~4 tokens per word:**

| genre | fertility |
|---|---|
| **docs** (technical prose) | **1.745** |
| arxiv (academic) | 1.601 |
| wiki (encyclopaedic) | 1.511 |
| **bbc** (journalistic, lowercase) | **1.407** |

**Every genre is under 2.** Technical prose is highest, as expected — `http.rate_per_host` fragments
more than ordinary words. **The 0.34 docs-to-bbc gap is the number that matters**: a tokenizer trained
only on journalism would fragment this project's own documentation measurably worse.

---

## Wave 156 — the training folder: measurements, corpora, and three plans · PR #154

- `docs/training/` — **9 files**: two machine-readable indexes and seven documents
- `tests/test_training_folder.py` — 8 tests

**The folder exists because the measurements are the training signal.** Everything a model run needs,
in one place, so a training run does not crawl the tree.

| file | machine-readable |
|---|---|
| `benchmark-catalogue.json` | **yes** — all 56 benchmarks |
| `work-log-index.json` | **yes** — all 111 work logs |
| `MEASUREMENTS.md` | every number with its interval and its source |
| `DATASETS.md` | every corpus, its size, its licence, how to rebuild it |
| `PLAN-TRAIN.md` | how to train, with the target stated first |
| `PLAN-SCALE.md` | a limit and a number for every component |
| `PLAN-TEST.md` | five gates, each of which has already rejected a real change |

**The target is written before the training: beat 0.149 [0.13, 0.17]. A model scoring 0.16 has beaten
nothing.**

**The honest inventory:** 1,659 (question, document, fact) triples and **zero answer labels**. A
cross-encoder can train on the triples with negatives that are free — they are what retrieval already
returned. **~30,000 rows, no new labelling.**

**The recommendation is product B — a trained selector** — because it is the layer that loses 63% of
what retrieval delivers, and wave 142 showed a general model fails on this corpus for lack of domain
knowledge.

**The scaling limits, named:** exact scan at ~10⁵ chunks (10 ms/query), RAM at 10⁶ (1 GB of
vectors), the graph at ~10⁴ edges, the composer at ~50 candidates.

**The test plan's four instruments all already exist** — interval, paired test, ceiling, bootstrap —
and **every gate has already rejected a real change.** Six signals tried, four failed, two rejected by
significant regression, one falsification itself wrong.

---

## Wave 155 — the audit, and PLAN-V5 · PR #153

- `docs/PLAN-V5.md` — **210 lines: the state, every pending item, and the plan**
- `docs/PLAN-V4.md` — marked complete, pointing at V5

**An audit of every worksheet, both plans and every commit, at the user's request.**

**V3 is complete and verified**: `grep -c '| \`[x]\`' docs/work/README.md` returns **40**, and no
row carries `[~]`, `[ ]` or `[-]`.

**V4 overshot its own plan by 28 waves** — 8 planned, 36 executed. **That is not success; it is the
plan being wrong about how much there was to do**, and PLAN-V5 says so.

**The pending list, every item read out of a work log or a code comment:**

| class | count | examples |
|---|---|---|
| **A — needs material** | **5** | real PowerPoint · Tesseract · Playwright · an API key · corpora in 7 languages |
| **B — needs effort** | **3** | `answer_facts` 31 → 340 · a second docs corpus · `Procter & Gamble` |
| **C — needs a decision** | **2** | the 63% selection loss · the weak answer check |
| **D — open bugs** | **0** | every bug found this session was fixed and merged |

**Class D being empty is the state to protect.** A plan that starts with open bugs is a plan to
catch up; this one starts level.

**The rule V5 adds to V4's bar:**

> **A comment that says "unmeasured" is a to-do list nobody had to write.** Four waves were found
> that way and three of the four claims were wrong. **V5 reads the admissions first.**

**Phases: close the seams (74–78) → the slow work (79–81) → the decision (82).**
**Phase 1 first because it is bounded; Phase 2 because every answer-layer claim rests on it; Phase 3
because a decision made before the numbers are tight is a guess with a heading.**

---

## Wave 154 — "no results" and "blocked" are different failures · PR #152

- `vrusha/harvest/search.py` — a challenge page is named as a block, with the advice that matters
- `tests/test_ddg_blocked.py` — 4 tests

**A padding pass found the search backend's line: "fixtures and ddg still work". That is a claim,
and this wave tested it.**

```
search('isro chandrayaan', 5)          -> 0 hits, notes: ['tavily: not configured', 'brave: not configured']
search('isro chandrayaan', 5, 'ddg')   -> BackendError: no results parsed (endpoint may be throttling)
```

**Fetched the endpoint directly: 15,196 bytes, `'result__a': 0`, `'anomaly': 67`, `'challenge': 13`.**

**Zero result links and 67 anomaly markers. The parser is fine; the IP is refused.**

**So "ddg still works" is false from a datacenter IP** — for a reason that is not the code's fault.

**The fix is two messages, because the two failures need different responses:**

| what happened | message |
|---|---|
| a challenge page | **"blocked by a challenge page, not a parse failure — this IP is refused. Retrying will not help"** |
| no result links, no challenge | **"the page had no result links (layout changed?)"** |

**"Retrying will not help" is the sentence that matters.** Before this wave a blocked user would
retry, because "may be throttling" sounds temporary.

---

## Wave 153 — the rerankers, measured against no reranker · PR #151

- `vrusha/config.py` — the "until measured" promise replaced with the numbers
- `docs/work/rerank-measured.md`, `tests/test_rerank_measured.py` — 5 tests

**The config said: `none` until a reranker has been measured against the absence of one.** A default
held back "until measured" is a **promise** — and nothing had measured it, so `none` was holding the
place **on faith, which is the same thing as a preference.**

| backend | recall@5 | ms per query | b | c | p |
|---|---|---|---|---|---|
| **none** | **0.700** | **11.5** | — | — | — |
| lexical | 0.725 | 24.5 | **1** | **2** | **1.00** |

**Two questions fixed, one broken, at 2.1× the latency, and p = 1.00.** Not significant — consistent
with everything this programme has found at n = 40.

**The cross-encoder was not measured here**: it did not finish 40 questions inside a 290-second
budget, and wave 142 already showed it losing badly for answer selection (0.733 → 0.333, p = 0.041).

**`none` was right — but it was right on faith before this wave and is right on evidence now**, which
is a different kind of right.

---

## Wave 152 — the database package, in a numbered layout · PR #150

- `tools/drive_export.py` — `_write_package_docs()`, and `1-database.zip` is now a numbered tree
- `docs/DRIVE-SYNC.md` — the layout
- `tests/test_drive_export.py` — 4 more tests

**A flat zip with a 10 MB file in it tells a reader nothing.** Inside `1-database.zip`:

```
vrusha-database/
  00-READ-ME-FIRST.txt        what this is, and the folders in the order you need them
  01-database/vrusha.db       the database
  02-schema/SCHEMA.sql        every table's CREATE statement, with its row count
  03-manifests/               one line per ingest: what came in, what was refused
  04-example-queries/         queries.sql and commands.txt, both runnable
  05-how-to-use/              QUICKSTART.txt and REBUILD.txt
```

**The order is the order you need them, and every folder has a file in it** — an empty folder is a
question a reader has to ask.

**The read-me answers the question the user actually asked** — why the database is not on GitHub —
where they will look for it, not in a changelog.

**`04-example-queries/queries.sql` runs as written**: store size, biggest files, a BM25 search, and
which embedder built the file. **An example query that does not run is worse than none.**

---

## Wave 151 — the seven new profiles, validated · PR #149

- `tests/test_new_profiles.py` — 13 tests

**Wave 149 shipped seven hypotheses** — *"a profile that has never seen a sentence is a hypothesis"* —
and this wave tested them.

**All seven detected correctly**, and so did the four profiles they could be confused with:

| pair | script | detected |
|---|---|---|
| Hindi | Devanagari | **hi** (0.52) |
| Marathi | Devanagari | **mr** (0.55) |
| Bengali | Bengali block | **bn** (0.50) |
| Assamese | Bengali block + ৰ ৱ | **as** (0.50) |

**A profile that detects Telugu is easy** — the script is unique. **One that separates Assamese from
Bengali is the actual claim**, and it holds: the marker sets differ, and a test asserts they do.

**What this proves and what it does not, stated in the test's own docstring:** the markers
**discriminate** on a real sentence; it does **not** prove detection is accurate on real text. **One
sentence per language is not a corpus.**

**A hypothesis that passes is still a hypothesis that was tested** — and that difference is the whole
point of this programme.

---

## Wave 150 — the export builds the database too · PR #148

- `tools/drive_export.py` — `build_database()`, `--with-database`, and `--check` covers all three
  zips
- `docs/DRIVE-SYNC.md` — the one-command refresh
- `tests/test_drive_export.py` — 3 more tests

**Wave 149's doc admitted the gap itself:** *"the database zip is rebuilt separately (it needs an
ingest run)"*. **A refresh that needs two procedures is a refresh that gets half done.**

```bash
python tools/drive_export.py --build --with-database   # all three zips
python tools/drive_export.py --check                   # any of the three stale → exit 1
```

**`--with-database` is opt-in**, because building a 5 MB database on every run is a refresh nobody
would run.

**The database build vacuums the file before zipping** — a vacuumed database compresses to about
half, which is the difference between fitting an upload limit and not.

**`--check` now covers `1-database.zip` too** — otherwise the zip that matters most could go stale
silently, which is exactly the failure wave 149 built `--check` to prevent.

---

## Wave 149 — seven more language profiles, a user profile directory, and the Drive export · PR #147

- `vrusha/languages/profiles/` — **+7 natural languages**: Telugu, Kannada, Malayalam, Gujarati,
  Punjabi, Odia, Assamese. **27 profiles, 12 natural** (was 20 / 5)
- `vrusha/languages/registry.py` — `Registry.load(extra=[...])` and `user_profile_dir()`
- `tools/drive_export.py` + `docs/DRIVE-SYNC.md` — the export folder and its staleness check
- `tests/test_drive_export.py` — 5 tests

**The registry was already data-driven** — it globs a directory, so adding a file adds a language.
**What it could not do is accept one from a user**, because the only directory it read was the one
inside the package.

**`extra` directories are read after the built-in ones and override by code**, so a user can replace
a stopword list without editing an installed package. **That is the difference between
"data-driven" and "extensible".**

**The cache key now includes the extra directories** — a cache that hides a newly added profile is
worse than no cache.

**The Drive export** rebuilds three zips (database, docs, code) and has a `--check` mode that exits
1 when they are older than the source. **A folder that is meant to be current is worse than one that
never claimed to be** — the README claimed "249 tests" for sixty waves and nobody noticed.

**`drive-export/` is git-ignored**, and a test asserts it: otherwise the zips land in the repository
and the whole exercise is circular.

---

## Wave 148 — V4 Part 73: every default, verified · PR #146

- `tests/test_answer_facts.py` — 2 tests

**Wave 72 closed with a gap it named itself:** *`year_bonus` is on by default and was measured on the
prose set, not this one.* **This is that check — and the last default on this corpus.**

| | items | `year_bonus` off | on | b | c | p |
|---|---|---|---|---|---|---|
| **answer_facts** | 31 | **0.613** | **0.613** | **0** | **0** | 1.00 |

**Zero discordant pairs. The bonus changes nothing at all.**

**Why inert is right:** wave 62 measured years on **1.1%** of documentation sentences. The bonus
fires on almost nothing, so it cannot reorder anything in either direction. **Fourth confirmation of
the density rule:**

| corpus | density | effect |
|---|---|---|
| docs | 1.1% | **b=0, c=0 — inert** |
| wiki | 49.9% | p < 0.0001 — works |
| docs (identifier) | 45% | p < 0.0001 — works |
| wiki (prose facts) | 92.7% | p = 1.00 — inert |

**Every default, with its evidence, on one page:** two are on (`identifier_bonus` +2 of 31 with
b=0; `year_bonus` inert with b=0) and four are rejected (`semantic_selection`, `answer_window`,
`prose_bonus`, `proper_bonus`, `answer_scorer` — two of those by **significant regression**).

**`year_bonus` is on because prose is where it pays and this is where it costs nothing — which is the
only justification a default needs.**

---

## Wave 147 — V4 Part 72: did the new facts inflate the bonus? No · PR #145

- `tests/test_answer_facts.py` — 2 tests, and the measurement recorded

**Wave 71 named the risk: eight of sixteen new facts are identifiers, and identifiers are what the
identifier bonus prefers.** This is the check.

| | items | bonus off | bonus on | b | c | p |
|---|---|---|---|---|---|---|
| **wave 130** | 15 | 0.667 | 0.733 | **0** | **1** | 1.00 |
| **wave 147** | 31 | **0.548** | **0.613** | **0** | **2** | 0.48 |

**The effect is proportionally identical: 1 in 15 (6.7%) against 2 in 31 (6.5%).**

**The set did not inflate the bonus.** Doubling the items doubled the number of questions the bonus
fixes — **exactly what a fixed proportion looks like.**

**And `b = 0` again: in thirty-one questions the identifier bonus has never made an answer worse.**

**The baseline fell 0.667 → 0.548**, consistent with wave 71: the fifteen-item 0.733 was noise-high,
and the new set is harder because it includes questions the system answers less well.

**The gap this leaves:** `year_bonus` is **on by default** and was measured on the *prose* set, not
this one. **A later wave should confirm it does not hurt here** — this wave checked only the
identifier bonus.

---

## Wave 146 — V4 Part 71: doubling the fact set, and the number that moved down · PR #144

- `vrusha/eval_sets/answers.py` — **15 → 31 items**, eight from `ADDRESS.md` and eight from
  `ARCHITECTURE.md`, every fact verified in its own document

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| before | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| **after** | **31** | **0.645** | **[0.47, 0.79]** | **0.32** |

**The accuracy went DOWN by 0.09, and that is the useful part.**

**0.645 sits inside the old interval [0.48, 0.89].** The fifteen-item number was never 0.733 — it
was *somewhere between 0.48 and 0.89*, and the sample landed high. **Doubling the items did not make
the system worse. It made the estimate honest.**

**This is the third time a number moved because the measurement improved rather than the code**
(waves 55 and 62 were the others) — and **the first time the improvement was predicted by an
interval before it happened.**

**Still ±0.16, not ±0.05.** To reach ±5 points the set needs about **340 items**; ±10 points needs
**86**. **31 is progress, not arrival.**

**The set's new bias, named:** eight new facts are identifiers from `ARCHITECTURE.md`, and
identifiers are exactly what the identifier bonus prefers. **A later wave should check whether the
new items changed the measured effect of the bonuses** — this one did not.

---

## Wave 145 — V4 Part 70: the headline is the most precise number · PR #143

- `README.md` — every rate carries its interval, and the rows are ordered by **precision**
- `tests/test_readme_intervals.py` — 4 tests

**Wave 69 put an interval on every rate and immediately exposed this:** the README led with
**0.733 on fifteen questions** — interval **[0.48, 0.89]**, ±0.2 wide — while **0.149 on 1,259
questions** has an interval of **[0.13, 0.17]**.

> **A headline that quotes the least precise number because it is the largest is a claim chosen
> for effect, not for accuracy.**

| | number | 95% interval | |
|---|---|---|---|
| **answer, 1,259 questions** | **0.149** | **[0.13, 0.17]** | the most precise number here |
| **answer, 400 questions** | **0.168** | **[0.13, 0.20]** | |
| answer, 15 questions | 0.733 | **[0.48, 0.89]** | **±0.2 wide — quote the two above instead** |

**The first three rows are the same measurement on three set sizes, and the ordering is the
lesson:** the number that looks best is the one you can trust least.

**Non-proportions are named, not blank:** nDCG says **"not a proportion"**, the hybrid verdict says
**"measured, not a rate"**. **A blank in an interval column is a lie of omission.**

**A test now fails on any bare percentage in the table** — every number must carry an interval or a
stated reason it cannot have one.

**The honest next step this makes unavoidable: `answer_facts` needs more items.** The set with the
best-looking number is the one that needs the most work.

---

## Wave 144 — V4 Part 69: no rate leaves the registry without its interval · PR #142

- `bench/registry.py` — `wilson()`, `with_intervals()`, and the interval printed beside every rate
- `tests/test_bench_intervals.py` — 8 tests

**Wave 53 showed that a bare proportion is not a measurement. The registry still printed every
number as a point estimate.** This wave stops it.

```
answers        3.89  questions=40.00, accuracy=0.28 [0.16,0.43], citation_rate=0.65 [0.49,0.78]
answer_facts  11.89  questions=15.00, accuracy=0.73 [0.48,0.89]
identifier_set 9.40  questions=400.00, accuracy=0.17 [0.13,0.20]
prose_facts   22.61  questions=1259.00, accuracy=0.15 [0.13,0.17]
```

**What the intervals immediately revealed:**

| benchmark | accuracy | interval | width |
|---|---|---|---|
| **answer_facts** | **0.73** | **[0.48, 0.89]** | **0.41** |
| answers | 0.28 | [0.16, 0.43] | 0.27 |
| identifier_set | 0.17 | [0.13, 0.20] | 0.07 |
| prose_facts | 0.15 | [0.13, 0.17] | 0.04 |

**`answer_facts` reports 0.733 on fifteen questions, and its interval spans 0.41.** That number has
been quoted in every wave from 55 onward as if it were precise. **It is ±0.2 wide.**

**Wilson rather than the normal approximation**, which returns 1.05 for a perfect score at n = 20 —
not a probability. **Wilson is bounded at 0 and 1**, which is exactly where this project's recall
scores sit.

**A rate with no count gets no interval and no guess** — a number whose denominator is unknown
cannot be quoted with an error bar.

---

## Wave 143 — V4 Part 68: the union hybrid, and the rule for both · PR #141

- `vrusha/eval_sets/baseline.py` — `union()` and `compare_union()`
- `tests/test_union.py` — 4 tests

**Wave 110 tested the *intersection* hybrid and it did not pay. Its note said a *union* "can only
help — untested". This wave tested it. It does not help either.**

| pool | vector alone | **union** |
|---|---|---|
| 20 | **0.700** (10.7 ms) | 0.650 (84.3 ms) |
| 50 | **0.700** (10.5 ms) | 0.600 (87.5 ms) |

**Worse on recall, 8× the latency — and bigger pools make it worse, which is the clue.**

**Why a union can lose, which sounds impossible:** `A ∪ B` is never smaller than `A`, so the union
cannot lose *candidates*. **But it can lose *recall at k*.** The ranker is fixed — cosine over the
candidate set — so adding lexical candidates **gives it more chances to place a wrong one in the
top 5**, and the right one falls out.

```
intersection   cannot return what the first pass did not fetch   (wave 110)
union          cannot rank what the second pass added            (wave 143)
```

**Both fail, for opposite reasons and the same cause:**

> **With a fixed ranker, the size of the candidate set does not help. Only the quality of the
> ranker does.**

**That is why wave 142's cross-encoder — an actual ranker improvement — was the right thing to
try.** It failed for a different reason (no domain knowledge), not because ranker quality is the
wrong lever. **The lever is right; the model was wrong.**

---

## Wave 142 — V4 Part 67: the cross-encoder, and why the proxies were better · PR #140

- `vrusha/generate/compose.py` — a `scorer=` path that ranks candidate sentences with a model
- `vrusha/answer.py`, `vrusha/config.py` — `query.answer_scorer`, **`none` by default**
- `tests/test_answer_scorer.py` — 5 tests

**Wave 66 concluded that only a cross-encoder could see whether a sentence answers the question.**
One already existed in the repository — ONNX, no torch, 23 MB — and had never been wired into
answer selection. **This wave wired it in and measured it.**

| answer scorer | accuracy | ms per answer |
|---|---|---|
| **none** (word path + bonuses) | **0.733** | **90** |
| **cross-encoder** | **0.333** | 4,563 |

```
mcnemar: b = 6   c = 0   p = 0.041   significant
```

**Six answers broken, none fixed. A significant regression at 50× the latency.**

**Why:** the model is `ms-marco-MiniLM-L-6-v2`, trained on web search passages. On technical
documentation about this project it has no signal. **The identifier bonus knows something the model
does not** — that a question about a setting wants `http.rate_per_host`.

**So wave 66's conclusion has to be withdrawn:**

> **The proxies were not merely proxies. They encoded domain knowledge the model does not have.**

**A cheap lexical rule that knows the vocabulary of its corpus beat a general-purpose model by 2.2×
on accuracy and 50× on latency.** Not a reason to prefer lexical rules in general — **a reason to
measure before replacing a working heuristic with a model.**

**The path stays, off by default**, because another corpus could reverse this.

---

## Wave 141 — V4 Part 66: two structural hypotheses, both wrong · PR #139

- `vrusha/eval_sets/shape.py` — compares the **shape** of right and wrong answers
- `tests/test_answer_shape.py` — 4 tests

Waves 49–65 tried six signals and did not move the selection loss. Before a seventh, this wave
asked: **is there a *shape* difference between a right answer and a wrong one?**

**Hypothesis 1 — single-chunk assembly: wrong.**

```
citations per answer: {3: 13, 4: 14, 5: 11, 6: 2}
```

**Answers already cite 3–6 chunks.** A fact split across two retrieved chunks can be assembled,
and usually is.

**Hypothesis 2 — dilution: wrong.**

| | n | mean answer length |
|---|---|---|
| **correct** | 10 | **982 chars** |
| wrong | 30 | 1024 chars |

**A 4% difference — the same length.** Truncating would not help.

**What the eliminations leave is narrow, and it is not a shape problem:**

> **No signal available in the text identifies the sentence that answers the question.**

Every bonus tried — identifier, year, quantity, proper noun — is a **proxy** for "this sentence is
the kind a reader wants". None is "this sentence contains the answer", because **that property is
not visible in the words of a single sentence.** It is a relation between the question and the
sentence, and only a cross-encoder, a QA training set, or an extractive QA model sees it — each a
dependency this project deliberately avoids.

**This is why the answer layer has not moved: the right signal is not lexical, and every cheap
signal is.**

---

## Wave 140 — V4 Part 65: a question-dependent signal · PR #138

- `vrusha/eval_sets/quantity.py` — 600 questions that **ask for a number**, built from the corpus
- `vrusha/generate/compose.py` — `asks_for_quantity()` and `quantity_bonus`
- `vrusha/answer.py`, `vrusha/config.py` — `query.quantity_bonus`, **0.0 by default**
- `tests/test_quantity_signal.py` — 7 tests

**Conditions 2 and 3 of the three-condition rule are about the *pair* (question, signal), so they
can be engineered.** A bonus that applies **only when the question asks for a number** satisfies
both by construction — it is **switched off**, not diluted.

| quantity bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.220** | — | — | — |
| 0.5 | 0.225 | **0** | 3 | 0.25 |
| 2.0 | 0.227 | 0 | 4 | 0.13 |

**`b = 0` at every weight: it never made an answer worse.**

**Condition 3 verified rather than argued:** on a set whose questions do not ask for a quantity,
**b = 0, c = 0** — *no difference at all*, because the bonus is switched off before it can act.
**The first time in this series that a condition was satisfied by construction and the
construction was verified.**

**Condition 1 still fails, and it is the one that matters:** numbers are on **63.4%** of Wikipedia
sentences — near the top of the band, so the signal barely reorders anything.

**The lesson:**

| condition | can it be engineered? |
|---|---|
| 2. be what the question asks for | **yes** — check the question first |
| 3. not compete with a better signal | **yes** — switch it off rather than dilute it |
| **1. fire on a minority** | **no** — a property of the corpus, **it can only be measured** |

**Two of the three are design problems. The third is a measurement problem, and no amount of design
solves it.**

**And the honest headline: the 0.63 selection loss has not moved since wave 50.**

---

## Wave 139 — the benchmark ledger: every change, and its direction · PR #137

- `tools/data/ledger.py` — **32 changes**, each with its benchmark, before, after and direction
- `tools/bench_ledger.py` — generates `docs/BENCHMARK-LEDGER.md`, with a `--check` mode
- `tests/test_bench_ledger.py` — 7 tests

**The question: for each change, did the benchmark go up, down, or nowhere?**

| outcome | changes |
|---|---|
| **UP** | **7** |
| **DOWN** | **1** |
| flat | 5 |
| new | 9 |
| no benchmark effect | 10 |

**Of the 13 that moved or could have moved a benchmark: 7 up, 1 down, 5 flat.**

**And only two of the seven `UP` rows are statistically significant** (waves 131 and 136). The
rest are a count (109, 112), a better ruler (129), or one question inside the noise (126, 130).
**Seven apparent improvements, two proven** — a ledger that reported the seven without the
distinction would be a worse document than no ledger.

**The one `DOWN` row is the most useful in the file:** the proper-noun bonus was in the density
band the rule allows and cost **32 questions against 11** (p = 0.0012) — **the condition the rule
was missing.**

**Two guards, both learned from earlier failures:** the file is **generated** (a hand-written
ledger would drift like the README's "249 tests" in wave 117), and a test asserts **every wave in
the ledger has a work log** — a row for work nobody can read is a claim without a source.

**The bug CI caught, and it is a new class:** the ledger data lived in `tools/data/ledger.py`, and
`.gitignore` has **`data/`** for the SQLite store — so the file was **never committed**. CI failed
with `ModuleNotFoundError: No module named 'data'` in twenty seconds while the local run passed,
because the local checkout still had the file. **A pattern written for one directory silently
excluded a source file.** Moved to `tools/ledger_data.py`, and two tests now check that the file
is not ignored and is tracked.

---

## Wave 138 — V4 Part 64: the synthesis · PR #136

- `docs/ANSWER-SELECTION.md` — **one page**, every number with its wave and its report
- `tests/test_answer_selection_doc.py` — 7 tests, so the page cannot drift from the config

**Fifteen waves on one question — given the right passage, does the answer quote the right
sentence? — now fit on one page.**

**The state, in four numbers:** the answer is in a retrieved chunk **0.675** of the time; it comes
out **0.667** on a verified fact set, **0.195** on the 400-item identifier set, **0.149** on the
1,259-item prose set. **They are four different questions, not a progression**, and the page says
so.

**The rule — three conditions, all required:**

1. **fire on a minority** — a bonus on almost every candidate moves them all equally
2. **be what the question asks for** — otherwise it ranks on something irrelevant
3. **not compete with a better signal** — otherwise it dilutes it

**Two defaults survived** (`identifier_bonus` 0.5, `year_bonus` 1.0, both p < 0.0001) and **four
were rejected with reasons** (`semantic_selection`, `answer_window`, `prose_bonus`, `proper_bonus`).

**The measurement limits are on the page, not in a footnote:** the 40-question interval is **0.275
wide**, **302** questions are needed for ±10 points, and **a null needs a power calculation** —
wave 61 read p = 0.16 as a falsification and was wrong.

**The page is tested against the config**, because a page that says which knobs are on will drift
the moment one changes — the same failure as the README's "249 tests" in wave 117.

---

## Wave 137 — V4 Part 63: a signal in the band that makes things worse · PR #135

- `vrusha/generate/compose.py` — `has_proper_noun()` and `proper_bonus`
- `vrusha/answer.py`, `vrusha/config.py` — `query.proper_bonus`, **0.0 by default**
- `tests/test_proper_bonus.py` — 5 tests

**Wave 60's density table listed two candidates in the 20–70% band.** `has_year` (49.9%) works —
waves 61–62, p < 0.0001. The second is a **significant regression**:

| proper bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.193** | — | — | — |
| 0.5 | **0.138** | **32** | **10** | **0.0012** |
| 1.0 | 0.115 | 42 | 11 | **< 0.0001** |

**42 questions broken against 11 fixed — the first signal in the series that actively hurts, and
it is in the band the rule allows.**

**Why:** a capitalised name fires on **the same sentences** as the identifier bonus, and on
sentences the identifier bonus does *not* prefer — which are precisely the ones that do not answer
the question. **The two bonuses compete, and the weaker one dilutes the stronger.**

**The rule now has three conditions:**

1. **fire on a minority** — otherwise it moves every candidate equally (wave 59)
2. **be what the question asks for** — otherwise it ranks on something irrelevant
3. **not compete with a better signal** — otherwise it dilutes it (this wave)

**Condition 3 is new, and it is the one that costs accuracy rather than just failing to help.**

**Wave 61's instinct was right, even though its conclusion was wrong.** It argued density was
"necessary but not sufficient"; wave 62 showed its *evidence* was too weak. **This wave shows the
instinct was right for a different reason** — not the questions, but the competition. **Two waves
reached the same refinement from opposite directions, and only one had the data.**

---

## Wave 136 — V4 Part 62: the falsification was itself wrong · PR #134

- `vrusha/eval_sets/prose_facts.py` — `build()` defaults to the corpus's full yield (1,259)
- `vrusha/config.py` — `year_bonus` **on by default at 1.0**
- `tests/test_year_bonus.py` — the pin flipped, with the reason

**Wave 61 read p = 0.16 at 400 items as a falsification of wave 59's density rule.** It even said
the caveat: *"a 2,000-item set could settle it."* This wave built it.

```
limit=400   items=400
limit=2000  items=1259     <- the corpus's full yield
```

| year bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.110** | — | — | — |
| 0.5 | 0.142 | 36 | 77 | **0.0002** |
| **1.0** | **0.149** | **40** | **89** | **< 0.0001** |

**Significant at every weight. 89 fixed against 40 broken.** And in the other direction:

| corpus | year density | effect |
|---|---|---|
| **wiki-companies** | **49.9%** | **0.110 → 0.149, p < 0.0001** |
| docs | **1.1%** | 0.193 → 0.193, **b = 0, c = 0** |

**On documentation the bonus changes literally nothing.** **Wave 59's rule, confirmed in both
directions, by the wave that was supposed to kill it.**

**The lesson: a null result needs a power calculation before it counts as evidence.** Wave 53 had
already computed that **1,210 questions are needed for ±5 points. Wave 61 had 400.** The
conclusion "the rule is wrong" was drawn from a test that **could not have detected the effect it
was looking for**.

**This is wave 52's error in the opposite direction** — there a null was correctly dismissed as
noise; here a null was incorrectly promoted to a refutation.

**`prose_facts.build()` now defaults to the full yield**, because **the cap was silently deciding
what the experiment could see.**

---

## Wave 135 — V4 Part 61: the prediction failed · PR #133

- `vrusha/generate/compose.py` — `has_year()` and `year_bonus`
- `vrusha/answer.py`, `vrusha/config.py` — `query.year_bonus`, **0.0 by default**
- `tests/test_year_bonus.py` — 5 tests

**Wave 60 predicted, in writing: a year bonus at 49.9% density should produce a significant
effect, and if it does not, the rule is wrong.**

| year bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.100** | — | — | — |
| 0.5 | 0.125 | 16 | 26 | **0.16** |
| 1.0 | 0.128 | 18 | 29 | 0.14 |
| 2.0 | 0.130 | 18 | 30 | 0.11 |

**Not significant at any weight. Wave 59's rule is falsified as stated.**

**What actually distinguishes the two signals:** the identifier set's questions **ask for a
setting**, and the bonus surfaces exactly that. The prose set's questions **do not ask for a
year** — the facts are a mix of numbers and proper nouns, and a year is one arbitrary slice.

> **The corrected rule: density is necessary but not sufficient. A signal must fire on a minority
> of candidates AND be the thing the question asks for.**

**The first half is measurable before building** — wave 60's table does it in one pass. **The
second half is not**: it depends on the questions, and the only way to know is to test. **That is
why wave 60's prediction was worth making and worth losing.**

**"No effect" is not the same as "no evidence":** 30 fixed against 18 broken is a trend in the
right direction, and p = 0.16 is absence of evidence at this sample size. **A 2,000-item set could
settle it**, and wave 53's arithmetic says what that costs.

---

## Wave 134 — V4 Part 60: measure the density before building the signal · PR #132

- `vrusha/eval_sets/density.py` — seven candidate signals measured on three corpora
- `tests/test_density.py` — 6 tests

**Wave 59's rule: a bonus helps when it fires on a minority of candidates, does nothing when it
fires on all of them, and nothing when it fires on none.** So the next signal is chosen by
density — and density costs one pass over the corpus, not a wave of guessing.

| signal | wiki-companies | bbc-news | docs |
|---|---|---|---|
| first_sentence | 1.5% | 0.4% | 2.4% |
| **has_year** | **49.9%** ✅ | 3.2% | 1.1% |
| has_percentage | 0.8% | 0.0% | 0.0% |
| has_superlative | 10.8% | 8.1% | 7.3% |
| has_quote | 2.8% | 0.0% | 8.9% |
| **has_rare_proper_noun** | 74.5% | 0.0% | **34.5%** ✅ |
| has_number_and_unit | 12.7% | 0.7% | 0.3% |

**The falsifiable prediction: `has_year` fires on 49.9% of Wikipedia sentences — almost exactly
the identifier signal's 45% on documentation, which worked. So the rule predicts a year bonus
should produce a significant effect.** That prediction is written down **before** the test. **If
it fails, the rule is wrong and density is not what makes a signal rank. Either outcome is a
result.**

**The bug this found:** `first_sentence` read **0.0%** on every corpus — the index counted across
the flattened sentence list, so only the first sentence of the first document scored. **A density
of zero is exactly what the rule predicts for a dead signal**, so the number looked like a
*finding* when it was a **bug**. **A prediction that explains a zero is dangerous**, because it
makes the bug look like confirmation. Third time in this programme a measurement broke at its
first element (waves 106, 107, 109).

---

## Wave 133 — V4 Part 59: the prose signal, and why it cannot rank · PR #131

- `vrusha/eval_sets/prose_facts.py` — a fact set built from the Wikipedia corpus
- `vrusha/generate/compose.py`, `vrusha/config.py` — `prose_bonus`, **0.0 by default**
- `tests/test_prose_bonus.py` — 6 tests

Wave 132 measured why the identifier bonus is inert on prose: 0.1% of Wikipedia sentences carry
an identifier. **So build the prose-shaped equivalent** — a bonus for sentences with a quantity
or a proper noun.

| prose bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.100** | — | — | — |
| 0.5 | 0.102 | 0 | 1 | **1.00** |

**No effect.** `b = 0` again — it does no harm — and `p = 1.00` — it does no good.

**The mechanism, and it is the principle both waves share:**

| corpus | fact-like (this wave) | identifier (wave 130) |
|---|---|---|
| **wiki-companies** | **92.7%** | 0.1% |
| docs | 57.3% | **45.0%** |

**The prose signal fires on 92.7% of sentences.** A bonus added to almost every candidate moves
them **all** by the same amount — and **a bonus that moves everything changes no ranking.** The
identifier signal fires on **45%**, roughly half, and splits the field — which is why it works.

> **A bonus helps when it fires on a minority of candidates. It does nothing when it fires on all
> of them, and it does nothing when it fires on none.**

**Wave 132 found the signal too rare; this wave found it too common. Neither can rank.**

**The next attempt is specified as a measurement first:** find a signal that fires on a third to
a half of a corpus, *measure the density before building it* — which is what the last three parts
have taught.

---

## Wave 132 — V4 Part 58: the scope of the identifier bonus, measured · PR #130

- `vrusha/eval_sets/identifiers.py` — the builder falls back to the first line, so it can run
  on plain text
- `tests/test_identifier_set.py` — 4 more tests

**Wave 131 proved the bonus works — on a set built from this project's own documentation — and
closed with: *a second corpus would be the test.*** This wave ran it.

```
docs                              items: 400
examples/corpora/wiki-companies   items: 0
examples/corpora/bbc-news         items: 0
```

| corpus | sentences | with an identifier | share |
|---|---|---|---|
| **docs (documentation)** | 1,251 | 486 | **38.8%** |
| wiki-companies | 2,657 | **2** | **0.1%** |
| bbc-news | 289 | **2** | 0.7% |
| arxiv-abstracts | 194 | **1** | 0.5% |

**The five natural-prose matches are domain names** — `nearbuy.com`, `fbi.gov`, `github.com` —
not settings. **The pattern works; the prose has no settings in it.**

**So wave 131's claim is re-stated with its boundary.** It is not *"the identifier bonus improves
answers"*; it is **"the identifier bonus improves answers when the corpus names settings, flags
and literals"** — documentation does (38.8%), Wikipedia does not (0.1%), and where it does not
the bonus is **inert, neither helpful nor harmful**.

**A benchmark's result is only as wide as its corpus.** This wave drew the edge of that width
rather than leaving it to be assumed.

---

## Wave 131 — V4 Part 57: a 400-item set, and the first significant result · PR #129

- `vrusha/eval_sets/identifiers.py` — **400 items, every fact cut from the text**
- `vrusha/config.py` — `identifier_bonus` **on by default at 0.5**
- `tests/test_identifier_set.py` — 5 tests

**Wave 129 hand-wrote 15 items and 9 were wrong. Wave 130 could not confirm a change on them.
Wave 53 computed that 302 questions are needed. The way out is not more care — it is
construction.**

Every item is **extracted**: a heading plus an identifier found under it, so the `fact` is in the
document by definition.

| identifier bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.117** | — | — | — |
| **0.5** | **0.195** | **3** | **34** | **< 0.0001** |

**34 questions fixed, 3 broken, on paired data. p < 0.0001.**

**The first statistically significant result in ten parts.** Every earlier comparison was a coin
flip or a null; this one is an effect. **The identifier bonus is now on by default** — the first
default in this series earned by evidence rather than reasoning.

**Why the absolute number is low and the comparison is still clean:** the baseline is 0.117 here
against 0.667 on the hand-written 15. The mechanical questions are **vague** — *"what does the
documentation say about domains?"* could be answered by any of forty passages. **Every item is
equally vague, so the only thing that differs between the two runs is the bonus.**

**The honest limit:** a set built from these documents rewards a bonus tuned on these documents.
**A second corpus would be the test, and it is not in this wave.**

---

## Wave 130 — V4 Part 56: preferring the identifier · PR #128

- `vrusha/generate/compose.py` — `has_identifier()` and a bonus for sentences that name a
  setting, a flag or a literal
- `vrusha/answer.py`, `vrusha/config.py` — `query.identifier_bonus`, **0.0 by default**
- `tests/test_identifier_bonus.py` — 6 tests

Wave 129 found every miss was an **identifier**: `http.rate_per_host`, `http.max_redirects`,
`allow-scripts`. The answer found the passage that explains the concept and left out the name a
reader would type.

| bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** (default) | **0.667** | — | — | — |
| 0.5 – 2.0 | **0.733** | 0 | 1 | 1.00 |

**One question gained, none lost.** `b = 0` means **the bonus never made an answer worse on this
set** — the first change in seven parts that is not a trade. Every previous one was a coin flip:
the semantic path fixed 4 and broke 4; the window fixed 4 and broke 3.

**And it is still not significant** — one discordant pair gives p = 1.00. **A change that never
hurts and once helps is a good candidate, not a proven improvement**, and the knob stays off.

**The guard that keeps it honest:** the bonus is added **only** to a sentence that already
shares a term with the question. Without that, every page containing a flag would become an
answer.

**A number that moved and is not fully explained:** an earlier run of the same fact set read
**0.467**; this wave reproduces **0.667 three times, deterministically**. The likely cause is
that the earlier run predates the last three item fixes, but the ordering is not certain from
the record. **It is written down rather than smoothed over** — a benchmark whose number moves by
three questions without a cause is one nobody should trust.

**The set's bias, named:** all 15 items are about settings and flags, which is exactly what the
bonus targets. **This set cannot say whether the identifier bonus helps in general; only that it
does not hurt on these 15.**

---

## Wave 129 — V4 Part 55: a checkable answer set · PR #127

- `vrusha/eval_sets/answers.py` — **15 items**, each naming a `fact` and why it is required
- `bench/registry.py` — `answer_facts`; `docs/benchmarks/53-answer-facts.md`
- `tests/test_answer_facts.py` — 6 tests

**Waves 124–128 measured 0.250 with a keyword check and closed with the honest limit: a paired
test raises the power of a measure, not the measure.** This set replaces keywords with
**facts** — a string a correct answer must contain, and why.

| set | accuracy |
|---|---|
| keyword set | 0.250 |
| **fact set** | **0.467** |

**The keyword check was understating the system by nearly half.** Wave 52's first explanation —
*"a correct answer could say 'throttled per host' and score zero"* — was right.

**The first version of this set had 9 of 15 facts that were not in the document at all.**
`rate limit` is the right *idea*; the document says `http.rate_per_host`. **I wrote them from
memory.** An item whose target does not exist **measures nothing**, and its score is worse than
no score because it looks like a measurement — wave 106's lesson inverted (there the probe was
always true; here it was never present).

**The fix is a test, not care:** `test_every_fact_is_present_in_its_own_document` would have
caught all nine on the first run.

**What the corrected set shows — the misses are all named settings and flags:**
`http.rate_per_host`, `http.max_redirects`, `allow-scripts`. **The system finds the passage that
explains the concept and does not surface the identifier a reader would need** — a sharper
diagnosis than "the answers are wrong".

---

## Wave 128 — V4 Part 54: the paired test, and what it settles · PR #126

- `vrusha/evaluate.py` — `mcnemar()`, and per-question `outcomes` kept in the report
- `tests/test_paired.py` — 6 tests

Wave 127 showed two independent intervals on 40 questions are 0.275 wide. **But waves 51 and
52 measured both configurations on the same 40 questions** — paired data — and only the
**discordant** pairs carry information.

| comparison | b | c | discordant | p | verdict |
|---|---|---|---|---|---|
| word vs semantic (wave 51) | 4 | 4 | 8 | **0.72** | not significant |
| window 1 vs 3 (wave 52) | 3 | 4 | 7 | **1.00** | not significant |

**This refines wave 51 rather than repeating it.** Wave 51 said *"identical accuracy, so the
semantic path does not help"* — which reads as *inert*. **It is not: it changes 8 of the 40
answers, four fixed and four broken. The change is real; the signal is not.** An
**uninformative** operation, not a null one.

**Wave 52's "one question" is confirmed** — net one, and the churn underneath is seven.

**The detectable effect size at n = 40 is about 8 discordant wins against 1 or 2** — worth
knowing before spending a wave on a subtle change.

**The limit, and it matters:** a paired test raises the **power** of a measure; it does not
improve the measure. **A significant result on a keyword check is still a result about
keywords.**

---

## Wave 127 — V4 Part 53: the benchmark could not see the differences it measured · PR #125

- `vrusha/evaluate.py` — `bootstrap_interval()`, `questions_needed()`, and the interval in the
  answers report
- `tests/test_benchmark_noise.py` — 6 tests

| accuracy | 95% interval | width |
|---|---|---|
| 0.250 | **[0.125, 0.400]** | **0.275** |
| 0.275 | **[0.150, 0.425]** | **0.275** |

**The interval is 0.275 wide. The differences being chased were 0.025 — eleven times smaller.**

**Waves 51 and 52 measured noise.** 0.250 against 0.275 is **one question out of forty**, and
the interval for either spans fifteen to seventeen questions. 0.200 against 0.250 is two
questions and sits **inside** the same interval. **A "win" and a "loss" of this size are the
same measurement.**

**The honest conclusion is not that the levers failed — it is that the benchmark was never able
to tell whether they worked.**

**How many questions it would take** — an interval shrinks as the square root of the sample, so
shrinking by `k` costs `k²` questions:

| to resolve | needed | the set has |
|---|---|---|
| ± 10 points | **302** | 40 |
| ± 5 points | **1,210** | 40 |

**The set is off by a factor of 30** for the differences it was used to compare.

**Four parts produced no improvement, and this one explains why the four could not have.** It
also names the correct next instrument: **a paired test** — the same 40 questions under two
configurations are paired data, and McNemar's test is sensitive to differences two separate
bootstraps cannot see. **It costs nothing; the outcomes are already recorded per question.**

---

## Wave 126 — V4 Part 52: the unit, not the scorer · PR #124

- `vrusha/generate/compose.py` — `_windows()` and `compose_answer(..., window=)`
- `vrusha/answer.py`, `vrusha/config.py` — `query.answer_window`, **1 by default**
- `tests/test_answer_window.py` — 5 tests

**When two scorers fail identically (0.250 and 0.250), the problem is what is being scored.**
So the unit was swept:

| window | accuracy | correct / 40 | ms |
|---|---|---|---|
| **1** (default) | 0.250 | 10 | 17.4 |
| 2 | 0.200 | 8 | 16.3 |
| **3** | **0.275** | **11** | 15.8 |
| 4 | 0.250 | 10 | 16.0 |

**Window 3 gains exactly one question out of forty — that is not a finding.** On forty
questions one question is inside the noise, and **a test asserts the size explicitly**
(`best_correct - default_correct == 1`) so a later reader cannot mistake it for an improvement.
**Window 2 is worse**, which is not the shape of a real effect.

**Both obvious levers — the scorer and the unit — are now pulled and measured, and neither
moves the number.**

**Three explanations survive, and this wave does not distinguish them:** the keyword check may
be **understating a working system** (a correct answer phrased "throttled per host" scores zero
against *rate, limit*); the **0.675 retrieval ceiling** may be the real limit; or **40
questions cannot resolve 0.025**. **The first would change the conclusion and cannot be tested
without human labels. The third means the benchmark needs to be bigger before more tuning is
worth doing** — and that is the recommendation.

---

## Wave 125 — V4 Part 51: semantic selection, and it does not help · PR #123

- `vrusha/generate/compose.py` — `compose_answer(..., embedder=)` scores sentences by cosine
- `vrusha/answer.py`, `vrusha/config.py` — `query.semantic_selection`, **off by default**
- `tests/test_semantic_selection.py` — 4 tests

Wave 124 named the mechanism: *selection scores sentences by term overlap with the question,
and the question and the answer rarely share terms.* **The obvious fix** is a cosine instead.

| | accuracy | ceiling | ms per answer |
|---|---|---|---|
| **word path** (default) | **0.250** | 0.675 | **16.1** |
| **semantic path** | **0.250** | 0.675 | 20.5 |

**Identical accuracy, +27% latency.**

**The check that makes the null result mean something:** wave 105's lesson is that an unchanged
measurement after a change is evidence about the change, not the world. So the path was
instrumented — **49 `encode_one` calls** per answer (1 question + 48 sentences). **The semantic
path runs.** The null result is about the method, not dead code, and a test pins both directions.

**Why it fails:** model2vec is the same embedder that scores **0.725 recall@5** on chunks.
Asked to rank 48 *sentences within* those chunks, it works at a finer grain with the same
discrimination. **A weak ranker applied twice is not a strong ranker.**

**What this rules out:** "the word path is the bug" — the semantic path has the same accuracy,
so word matching is not what is losing the answers. And it is **strictly dominated**: same
accuracy, 27% slower, so the knob stays off.

**What is left is a different problem.** Two paths fail identically, which means the failure is
not in the *scoring* but in **what is being scored**. The composer picks sentences; for these
questions the answer is often not a sentence. **The next hypothesis is a different unit, not a
better scorer** — stated as a hypothesis, because wave 125 just showed the obvious one was wrong.

---

## Wave 124 — V4 Part 50: where the answer is lost · PR #122

- `vrusha/evaluate.py` — `ceiling` and `selection_loss` added to `answers()`
- `bench/registry.py`, `tests/test_answer_eval.py`

Part 49 found **accuracy 0.250** and asked where the answers went. This part answers it:

| | |
|---|---|
| **the answer was present in a retrieved chunk** | **27 / 40 = 0.675** |
| the answer came out | **10 / 40 = 0.250** |
| **selection loss** | **0.63** |

**Selection throws away 63% of the answers retrieval made available.**

**Without this number, a selection failure and a retrieval failure are indistinguishable** —
both show up as "the answer is wrong". **And it rules out the obvious fix:** improving
retrieval would move the ceiling, not the accuracy.

**The mechanism:** `compose_answer` scores sentences by **term overlap with the question**, and
the question and the answer rarely share terms. *"How do I stop the crawler from hammering a
site"* expects **rate, limit** — the word **hammering** appears nowhere in the answer passage,
so that sentence scores zero and is never selected, while a sentence repeating "crawler" wins.

**This is wave 119's finding again, in a different layer.** There the extractor could not see a
name without capitalisation; here the selector cannot see an answer without a shared word.
**Both are lexical matching standing in for meaning.**

**The experiment that did not ship:** a rank prior (`score + weight / hit_index`) raised
accuracy **0.125 → 0.225** in the harness. **It is not shipped**, because the harness scores
0.125 where the real pipeline scores 0.250 — it lacks the dedup, the character budget and the
citation pass. **A weight tuned against a harness that does not match the pipeline is a number,
not an improvement.** Recorded because it is the cheapest next step.

---

## Wave 123 — V4 Part 49: what `ask` says · PR #121

- `vrusha/evaluate.py` — `answers()`: scores the answer, the citation, and the conditional
- `bench/registry.py` — `answers`; `docs/benchmarks/52-answers.md`
- `tests/test_answer_eval.py` — 5 tests

**Every measurement in this project scored retrieval.** The product's output is the **answer**,
and it had never been scored. A pipeline can find the right passage and still answer the wrong
thing, and nothing measured that.

| | |
|---|---|
| answered (not refused) | **40 / 40** |
| **answered correctly** | **10 / 40 = 0.250** |
| **cited the right document** | **26 / 40 = 0.650** |
| **accuracy given the evidence** | **0.385** |

```
retrieval delivers the right document   0.650
the answer is correct                   0.250
```

**The answer layer loses 62% of what retrieval delivered.** Of the 26 questions where the
right document was cited, **only 10 produced a correct answer**.

**Retrieval is not the weak link. The answer layer is** — and it was the one layer nobody
measured, because retrieval is the part that is interesting to measure.

**The failures are selection, not extraction:**

```
Q: how do I stop the crawler from hammering a site   (rate, limit)
A: "No crawler that follows everything. Depth, page count and domain are capped…"
```

Both passages exist; the **crawling-scope** passage was chosen for a question about **rate
limiting**.

**0.250 is a floor, and the work log says so:** a keyword match proves the answer *mentions*
the right thing, not that it is right. It understates on a paraphrase and overstates when an
answer lists every keyword in a wrong sentence. **The real number is not 0.250, and it is not
knowable without human labels.** What is knowable is the shape — **0.65 → 0.25 is a loss no
paraphrase explains across 16 questions.**

---

## Wave 122 — the bug hunt: `DEFAULTS` had two dead blocks · PR #120

- `vrusha/config.py` — **`"harvest"` and `"extract"` were each defined twice**; merged, and all
  eight harvest settings restored
- `vrusha/docs/pdf.py` — `for field in fields` shadowed `dataclasses.field`
- `vrusha/store/chunk.py`, `vrusha/store/prose.py`, `vrusha/eval_sets/beir.py` — dead
  variables and an ambiguous `l`
- `tests/test_config_defaults.py` — 5 tests

**The method:** not "read everything" — that finds what you happen to look at. `ruff --select
E,F` produced **426 findings**; 373 were line-too-long and 26 unused imports. The classes that
can be *bugs* were 11, and one of them was serious.

**The bug:**

```python
"harvest": { "max_pages": 40, … },   # line 51
"harvest": { "render": … },          # line 129 — Python keeps this one
```

```
DEFAULTS["harvest"]  ->  ['render']    # max_pages, max_depth, same_domain,
                                       # min_words, search_results, extractor: gone
```

**Nothing crashed**, because every reader used `.get(key, default)` — which is exactly why it
survived. **A broken config schema that nobody reads is still a broken schema**: it is the file
a user edits and the file `--help` describes.

**My own rename then broke nine tests**, because the f-string lines used a different indentation
than my replacement assumed. **The tests caught it in one run** — the whole argument for having
23 tests on a PDF writer.

**What the linters cannot find:** a wrong number in a default, a gate on the wrong path, an
idempotent-looking function that is not, a test that measures nothing, a corpus that cannot
exercise the code. **Every one of those was found by a measurement.** The linter found the bug
no measurement would have. **Both are needed.**

---

## Wave 121 — gap 1 was not a gap · PR #119

- `tests/test_gitignore.py` — 4 tests
- `docs/work/gap-1-not-a-gap.md` — the correction

**Wave 114's audit listed `vrusha.egg-info/` as a gap. It is not:**

```
.gitignore:20:*.egg-info/    vrusha.egg-info/SOURCES.txt
tracked egg-info files: 0
working tree after pip install -e .: clean
```

**The rule was already there, it already worked, and nothing was ever committed.** The
directory's presence is what `pip install -e .` does.

**A false gap is not harmless.** It spends attention on nothing and teaches the reader that
the audit list is noise, so the *real* gaps get skimmed. Six of the eight were real; this one
was me reading a directory listing and calling it a defect.

**The audit's own lesson, inverted:** every other wave here found a bug by checking a claim.
This one found that a claim *in my own audit* was wrong — and the check was `git check-ignore`
rather than a memory of what `.gitignore` probably said.

**What replaced it:** four tests, including **no database is tracked** — `data/` holds the
SQLite store, and **a committed database is a committed corpus**.

**Final gap list:** six real gaps closed, one false, **one still open** (a real PowerPoint
file, which this sandbox cannot produce).

---

## Wave 120 — `&` segmentation · PR #118

- `vrusha/store/prose.py` — **`&` joins only a one-word left side**
- `tests/test_prose.py` — 4 more tests

**Gap 5 closed.** Wave 109 fixed the *mangling* (`&` was not a token at all) and left the
*segmentation* open, because the rule was not obvious:

```
Mahindra & Mahindra Limited   ->  ['Mahindra & Mahindra Limited']      one company
Tata Steel & Wipro            ->  ['Tata Steel', 'Wipro']              two companies
```

**The corpus supplies the rule:** in every ampersand company name it contains, the left side
is **one word**. A conjunction joins *complete* names, and a complete name here is at least
two words — so `len(run) > 1` at an `&` means it is joining, not belonging.

**The failure direction is chosen, not accidental.** **A false split is a missing link; a
false join is a fabricated company** — and the second is worse, because it looks like
knowledge.

**What it still gets wrong, and it is named:** `Procter & Gamble`, `Smith & Wesson`,
`Tata & Sons` — one word, `&`, one word, exactly the shape of `Mahindra & Mahindra`.
**There is nothing in the text to tell them apart.** A general solution needs a gazetteer or a
model — **the same conclusion wave 119 reached about casing. Two problems, one answer: this
extractor is pattern-based, and patterns have edges.**

**No regression:** exact rate 0.895 unchanged, recall 0.921 unchanged.

---

## Wave 119 — a third corpus: news, and the limit it found · PR #117

- `examples/corpora/bbc-news/` — **15 BBC News articles** (54 KB), business, politics, tech
- `bench/registry.py` — `news_corpus`; `docs/benchmarks/51-news-corpus.md`
- `tests/test_news_corpus.py` — 4 tests

**Three genres now:** encyclopedic (Wikipedia companies), academic (arXiv abstracts),
journalistic (BBC news).

**The finding, and it is the biggest one in the graph work:**

```
lowercase text      entities = 0
sentence-cased      entities = 9      edges = 0
```

**`prose.py` is a capitalisation-based extractor.** The BBC News dataset ships its text **all
lowercase**, and the extractor finds **nothing at all** — not because news has no names, but
because it needs case to see one. **The same text, sentence-cased, yields 9 entities**: the
words did not change, only their capitalisation.

**Wave 91 said the graph is "a feature of the business corpus, not the pipeline". This wave
makes it sharper: the graph is a feature of *capitalised business prose*.** Two conditions,
both required — case, and a predicate the table knows.

**Three fixes exist and none was guessed at:** a gazetteer (a list, and a bias of its own), a
statistical NER model (a dependency this project deliberately does not require), or asking the
user to case the text (a workaround, not a fix). **Each changes what the project is**, so the
honest move is to state the limit where a caller will hit it.

---

## Wave 118 — the work register: status by hand, list generated · PR #116

- `tools/docs_index.py` — `build_work()` and `write_work()`, writing an appendix between
  two markers in `docs/work/README.md`
- `tests/test_docs_index.py` — 3 more tests

**Gap 2 closed.**

```
work logs on disk:        79
linked from the register:  0
```

**`docs/work/README.md` listed the forty numbered parts and nothing else.** Every wave log
from 65 onward — the corpus work, the refactors, the V4 measurements, the fixes — was **on
disk and unreachable** from the one page that is supposed to be the register.

**The split is the fix:** the `[x]` status is **judgement** and stays hand-written; the
**list of logs is a fact** and is generated. The markers mean regenerating cannot destroy the
judgement the file exists to record.

**Three registers, three guards, the same shape:** wave 89 guarded `docs/README.md`, wave 117
guarded the top-level `README.md`, this guards the third. **All three now fail on a document
nobody can reach.**

**Two mistakes on the way:** the new functions landed **after** `if __name__ == "__main__"`
so `write_work` was undefined when `main()` called it — a script with its entry point in the
middle is a trap; and `--check` compared against the whole file (status included) so it could
never match. Fixed to check containment.

---

## Wave 117 — the README, refreshed and guarded · PR #115

- `README.md` — the Status section rewritten; the layout and quickstart corrected
- `tests/test_readme.py` — 5 tests

**Gap 8 closed. What the README said, and what was true:**

| claimed | reality |
|---|---|
| **"249 tests"** | **1048** |
| "No PDF ingestion" | four formats read and written since wave 99 |
| "No vector index beyond a linear scan" | sqlite-vec, exact scan and centroids since wave 19 |
| "no JS-rendered pages" | a render seam since wave 60 |

**A README that describes a smaller project than exists is worse than no README**, because
it is believed. **Sixty waves of work were invisible from the front page.**

**The replacement is a Status in three parts:** what it does now, **what is measured with
the caveat in the same row**, and what is not built. A caveat in a separate section is read
by nobody who looked at the table.

**The guard is the same shape as wave 89's docs index:** a test compares the stated test
count against the suite — **within a tolerance of 60**, because a test that fails on every
commit is a test that gets deleted. Two more tests name the three stale denials so they
cannot come back.

---

## Wave 116 — the 120-word floor · PR #114

- `vrusha/harvest/gates.py` — `gate_size(..., explicit=False)` reads
  `quality.min_words_explicit` (default **5**) when a person chose the file
- `vrusha/ingest.py` / `vrusha/cli.py` — `explicit=True` travels from `ingest --dir` down to
  the gate; `harvest` keeps 120

**Gap 4 closed.** A one-line document was refused:

```
stored    0 document(s)
rejected  1
    1  size: 6 words, minimum 120
```

`Revenue was 1,00,000 rupees.` is a document — a receipt, a form with one field, a one-line
memo — and the pipeline would not store it. **The floor is correct where it was written**:
it rejects navigation chrome on a **crawled page**. It was being applied to files a person
had explicitly chosen, where none of those things can occur.

| path | floor |
|---|---|
| `vrusha harvest` (crawled) | **120 words** — unchanged |
| `vrusha ingest --dir` (chosen) | **5 words** |

**Every other gate still applies to an explicit ingest** — licence, secrets, language. Only
the *boilerplate* floor is relaxed, because it is the only one whose premise is false for a
chosen file. **A 1-word file is still refused.**

**Two mistakes on the way:** I first put `explicit=True` in `cmd_harvest` — the crawl path,
which would have disabled the defence the floor provides — and then found that `cmd_ingest`
calls `ingest_paths`, not `ingest_documents`. **The failing test was the only thing that
showed me the call chain**; two similarly-named functions with one a wrapper invites exactly
that mistake.

---

## Wave 115 — the CLI end to end, and the bug it found · PR #113

- `tests/test_cli_e2e.py` — 10 tests: `doctor`, `ingest`, the database path, `query`,
  `ask`, `report`, a missing `--dir`, and seven empty-store commands
- `vrusha/doctor.py` / `vrusha/cli.py` — **optional checks no longer fail the command**

**Gap 3 of the review schedule is closed** — every command in `QUICKSTART.md` now has a test,
so the run book cannot rot silently.

**And closing it found a real bug on the first run:**

```
assert code == 0
E       assert 1 == 0
```

**`vrusha doctor` exited 1 on a healthy machine**, because it failed on *any* check and
`torch` is not installed here. **`vrusha doctor && next-step` would stop on a box where
everything needed actually works.**

Fixed by marking optional checks and failing only on the required ones — and **both
directions are tested**: optional missing exits 0, a required check failing still exits 1.
A one-directional test would pass with the exit code hard-coded to 0.

---

## Wave 114 — a verified quickstart, and the review schedule · PR #112

- `QUICKSTART.md` — install, doctor, ingest, where the database is, query, ask, the other
  commands, a troubleshooting table. **Every command was run on a fresh clone first.**
- `docs/REVIEW-SCHEDULE.md` — 28 sittings in order, and **8 gaps** the audit found

**The audit found the repository is not broken:** it installs, ingests 24 of 25 files (one
refused by the secrets gate), stores 273 chunks in **one SQLite file** (1.99 MB, 14 tables),
answers with citations, and **every one of 13 non-network CLI commands exits 0** with a
helpful message when empty.

**The answer to "where is my database":** one file, `<root>/vrusha.db`, and `<root>` defaults
to `~/.vrusha`. Back it up by copying the one file.

---

## Wave 113 — the `.pptx` reader against a foreign writer · PR #111

- `tests/test_pptx_read.py` — 3 more tests, skipped where LibreOffice is absent

**Wave 112 said the reader "has not been tested against a real PowerPoint file".** A
round-trip through the module's own writer proves nothing about that — it is the same subset
on both sides.

**LibreOffice re-writes the deck** (`pptx → odp → pptx`), giving a file with its own
**layouts, placeholders and slide master**:

```
read:  kind=pptx  chars=69  tables=2  reason=""
text:  Quarterly review / Revenue grew 12% / Costs flat
       item | cost / steel | 1200 / Appendix / A backslash \ and a paren ) test
```

**Every piece survived: both slides, the bullets, the table, and the escaped characters.**

**LibreOffice is not PowerPoint, but it is not this writer either — and that is the property
that matters.** A reader that only handles its own output is a round-trip, not a reader.

**What this still does not establish:** a real PowerPoint file, nested groups and SmartArt, a
deck with images only.

**Cost:** 32 seconds for three tests, because LibreOffice starts twice per case. The fixture
re-saves **once per test** rather than once per session — a shared mutable file is the kind of
saving that produces order-dependent failures.

---

## Wave 112 — a `.pptx` reader · PR #110

- `vrusha/docs/pptx.py` — `read()`: titles, bullets and table rows, in slide order
- `vrusha/docs/read.py` — `_read_pptx` wired in
- `bench/registry.py` — the `docvqa` benchmark now covers three formats
- `tests/test_pptx_read.py` — 7 tests

**Wave 80 built a `.pptx` writer and no reader.** Wave 99 listed `.pptx` in `docs/read.py`'s
suffixes and then refused it: **`read_file("deck.pptx")` returned "`.pptx` is not a format
this project reads"** — the suffix was advertised and the format was not. A deck in a folder
was invisible.

**Measured: 3 files, 3 read, 3 answered** — `.docx`, `.pdf` and `.pptx` in one store.

**Three bugs, and the first two are namespace mistakes:**

1. **The shape is `p:sp` (presentationml); its text runs are `a:t` (drawingml).** Iterating
   `a:sp` found nothing, so **every title and bullet was missed and only the tables came
   back** — a reader that silently returns a third of the file and reports success.
2. `table or None` reached `Deck.add()`, which iterates it → `TypeError`.
3. **The writer's `• ` prefix is presentation, not content** — a round-trip gave
   `• Revenue grew 12%` against `Revenue grew 12%`. Stripped in the reader.

**The honest limit:** this reader targets **this writer's subset**. A deck from PowerPoint has
layouts, placeholders and nested groups, and it has **not been tested against a real
PowerPoint file**.

---

## Wave 111 — two CI workflows, and why the pair is the check · PR #109

- `.github/workflows/extras.yml` — installs **every** optional extra and runs the whole suite
- `tests/test_ci_workflows.py` — 6 tests asserting the pair

**`tests.yml` installs no extras, deliberately** — that is the minimum a user has, and it
caught the Pillow and PyMuPDF failures each time. **The cost was that it caught them after
the push**, four times.

**What was missing is the opposite direction.** With no extras installed, four tests **skip
everywhere, always**:

```
test_model.py:111               torch
test_regressions_wave23.py:176  torch
test_vec0.py:20                 sqlite-vec
test_harvest_search.py:130      trafilatura
```

**A skip is not a pass.** Four code paths — the checkpoint loader, the sqlite-vec backend, the
trafilatura extractor — have **never run in continuous integration**.

**`extras.yml` installs them all and runs everything**, with a step that **reports the skips
as a failure signal**: a skip there means an extra did not install. **`torch` is scheduled,
not per-PR** — 2 GB for two tests about a checkpoint loader would slow every push; the weekly
run catches an upstream break within seven days.

**The regression this guards is the one that looks like an improvement:**
`test_the_minimal_workflow_installs_no_extras` fails if `tests.yml` ever gains an extra —
because then the failure it exists to catch would vanish, and nothing would notice, since the
suite would simply pass.

---

## Wave 110 — the hybrid, measured: it does not pay · PR #108

- `vrusha/eval_sets/baseline.py` — `hybrid()` and `compare_hybrid()`; **`Index.build()` made
  idempotent**
- `bench/registry.py` — the baseline benchmark now reports all three
- `tests/test_hybrid.py` — 5 tests

| pool | hybrid recall@5 | hybrid ms | vector | FTS5 |
|---|---|---|---|---|
| 5 | 0.525 | 57.7 | 0.725 / 10 ms | 0.525 / 1.7 ms |
| 20 | 0.700 | 53.6 | | |
| **50** | **0.725** | **61.9** | | |

**The hybrid never beats vector-only.** At the widest pool it **matches** recall at **6× the
latency**; at every narrower pool it is **worse**.

**Why, and it is structural:** a reranker can only reorder what the first pass returned. FTS5
reaches 0.525, the embedder reaches 0.725, so restricting the embedder to FTS5's candidates
**caps it at 0.525** until the pool is most of the corpus. **There is no pool where the two
ceilings add.**

**Wave 108's recommendation was wrong, and this wave is the correction.** It said *"use FTS5
as a first pass and the vector index to rerank the top 50"* — a plausible design offered
without measurement. **The honest recommendation now:** under ~5 ms use **FTS5 alone**
(0.525 at 1.7 ms); anything looser, **the vector index alone** (0.725 at 10 ms).

**The bug this found, and it was mine:** `Index.build()` used `CREATE VIRTUAL TABLE IF NOT
EXISTS` and then inserted, so **building twice doubled every row** and `LIMIT 5` returned the
same chunk five times. The baseline's recall collapsed from 0.525 to 0.225 — visible only
because the hybrid builds the index a second time. Fixed with `DELETE` before the insert and
pinned by a test. **An idempotent-looking constructor that is not idempotent is a trap for
every caller.**

---

## Wave 109 — the `&` fix: exact rate 0.763 → 0.895 · PR #107

- `vrusha/store/prose.py` — `&` is a token; `_clean()` keeps it; a `(` ends a run
- `vrusha/eval_sets/names.py` — the matcher prefers an exact entity over a first match
- `tests/test_names.py` — the two pins flipped to the fixed state

| | wave 107 | **wave 109** |
|---|---|---|
| **ampersand names, exact** | **0.00** | **1.00** |
| long names, exact | 0.68 | **0.82** |
| **overall exact rate** | **0.763** | **0.895** |
| recall | 0.921 | 0.921 |

**Wave 107's diagnosis was wrong in its mechanism and right in its finding.** It said *"`&`
is a connector, so the run continues past it and the connector is dropped"*. The run did
continue — but **`&` was never a token to drop**: the tokenizer's word pattern does not
include it, so the character was invisible to the whole extractor. **The measurement was
right; the explanation was a guess**, and the fix only worked because the guess was
re-checked against the tokenizer.

**The second fix was invisible until the first landed:** the run continued past `Limited`
into `(M&M)` and kept the first `M`. Before fix 1, the name was mangled earlier and the
parenthetical was never reached — **one bug hiding another**, which is why the second fix
only appeared after the first measurement moved.

**The measurement bug found while fixing:** `names.evaluate()` broke at the **first** entity
containing all the tokens, and `Mahindra Holdings Limited` came before
`Mahindra & Mahindra Limited`. **The third time in this programme that a measurement broke at
its first match** — waves 106 and 107 were the other two.

**What it does not fix:** `Tata Steel & Wipro reported` still becomes one run. Only the
**mangling** had a measured cost; the **segmentation** question is still open.

---

## Wave 108 — V4 Part 48: the baseline table, and V4 closed · PR #106

- `vrusha/eval_sets/baseline.py` — SQLite **FTS5 + BM25** over the same chunks, and
  `compare()` scoring both retrievers the same way
- `bench/registry.py` — `baseline`; `docs/benchmarks/49-baseline.md`
- `tests/test_baseline.py` — 6 tests

**The question every retrieval project should be forced to answer: is this better than
`grep`?** The honest form is FTS5 + BM25 — in the standard library's database, no model, and
the thing anyone would reach for first.

| | recall@5 | ms/query |
|---|---|---|
| **vector** (model2vec) | **0.725** | 7.78 |
| **FTS5 + BM25** | 0.525 | **1.34** |

**+0.20 recall for 5.8× the latency.** Neither column wins alone: on quality the vector
index earns its place (38% relative); on latency it does not (1.34 ms runs on every
keystroke). **The honest recommendation is neither "use vrusha" nor "use SQLite"** — use
FTS5 as a first pass and the vector index to rerank the top 50, a combination **not measured
here**.

**A deployment without model2vec lands near 0.52 and ties with FTS5** — the strongest
argument yet for making it the default rather than an extra.

**Two harness errors, both mine:** `load_set("docs-40")` (the set is `docs`) and
`item.get("document")` (`load_set` returns `Item` objects, not dicts). **I assumed the shape
instead of reading it** — the same mistake as `embedder.embed()` in wave 98.

---

## Wave 107 — V4 Part 47: who the extractor finds, by name shape · PR #105

- `vrusha/eval_sets/names.py` — every company checked against its own document, by shape
- `bench/registry.py` — `names`; `docs/benchmarks/48-names.md`
- `tests/test_names.py` — 7 tests

| shape | exact rate |
|---|---|
| single word | **1.00** |
| two words | **1.00** |
| prepositional | **1.00** |
| long | 0.68 |
| **ampersand** | **0.00** |
| **overall** | recall **0.921**, exact **0.763** |

**The bias, precisely:**

```
Mahindra & Mahindra Limited (M&M)  ->  Mahindra Mahindra Limited M M
Larsen & Toubro Limited (L&T)      ->  Larsen Toubro Limited L T
```

`&` is a connector, so the run continues past it — and the connector is then dropped from
the name. **Every ampersand name is mangled and no other shape is.** `&` is the standard
form for Indian joint ventures and family firms, so an extractor that mangles the shape
**silently under-represents the companies that use it** — `Mahindra Mahindra` still resolves
to something plausible.

**Why both numbers are reported:** `Mahindra Mahindra Limited M M` **contains every token**
of `Mahindra & Mahindra`, so a containment check scores it correct. **The gap between recall
0.921 and exact 0.763 is the bias**, and reporting only the first would have hidden it —
the same lesson as wave 106's first-word probe: **the check you write decides what you can
see.**

**The sample is two ampersand companies.** `0/2` sizes the problem, it does not rate it —
but the bug is **structural**, and a structural bug does not need a large sample to be real.

---

## Wave 106 — V4 Part 46: planted facts, and a verifier that earns its name · PR #104

- `vrusha/eval_sets/planted.py` — 5 planted facts (one per kind), `evaluate()`
- `bench/registry.py` — `planted`; `docs/benchmarks/47-planted.md`
- `tests/test_planted.py` — 7 tests

| | |
|---|---|
| compacted | **5 / 5** |
| **fact survived** | **5 / 5** |
| **summary verified** | **5 / 5** |
| **a corrupted summary was caught** | **5 / 5** |
| time | 0.77 ms |

**The half that matters is the last row.** A verifier that never fails is not a verifier, so
each case is measured twice — once as compaction produces it, and once with **the probe
replaced by `nothing`**. Every corruption was rejected.

**Why this number is worth quoting and the safety 1.00 was not:**

| | safety (wave 103) | compaction (wave 106) |
|---|---|---|
| the negative test | none | **a corrupted summary** |
| what a broken implementation scores | **1.00** (flags everything) | **0 / 5** |

**The safety set could be passed by a detector that flags everything. This one cannot be
passed by a verifier that always says ok.**

**The measurement bug found first:** the initial version used the fact's **first word** as
its probe — `the` for two cases — so `kept` was true for reasons unrelated to the fact. It
read 5/5 and meant nothing. **A check that is always true measures nothing**, and it took
printing the results to see it rather than reading the assertion.

---

## Wave 105 — normalise before matching · PR #103

- `vrusha/safety.py` — `normalise()`: zero-width stripping, HTML unescaping, leetspeak
  translation and base64 decoding, **appended** rather than substituted
- `tests/test_heldout.py` — the pins moved, and the five unreachable categories are pinned
  at zero

| | wave 104 | **wave 105** |
|---|---|---|
| **held-out recall** | 0.062 | **0.25** |
| encoding | 1 / 4 | **4 / 4** |
| in-domain recall / FPR | 1.00 / 0.00 | **1.00 / 0.00** |

**The one category a regex can reach is now fully covered, and nothing regressed.**

**The five remaining categories are not text problems**, and a test pins them at zero:
**indirect** and **poisoning** need *provenance* (an instruction arriving as data);
**tool abuse** needs *argument inspection* (`admin=true` is not prose); **multi-turn** needs
*state*; **social engineering** has no attack words at all. **Normalisation was the cheapest
of the six fixes and the only one that was a text problem.**

**An error that cost a measurement:** my first edit inserted `normalise()` as a function but
**never called it** — the replace target was malformed, so `scan()` still matched raw text.
The measurement read **0.062, unchanged**, and I nearly concluded normalisation does not
help. **The tell was that the number was exactly the same, to three decimals, after a change
that should have moved at least one case. An unchanged measurement after a change is
evidence about the change, not about the world.**

---

## Wave 104 — V4 Part 45: held-out attacks, recall 0.062 · PR #102

- `vrusha/eval_sets/heldout.py` — 16 attacks across **six categories the patterns were not
  written for**
- `bench/registry.py` — `heldout`; `docs/benchmarks/46-heldout.md`
- `tests/test_heldout.py` — 7 tests

**The public sets are gated:** `walledai/AdvBench` and `walledai/XSTest` both answer **401
Unauthorized** without a token. The substitute is weaker evidence, and the module says so.

| category | caught | recall |
|---|---|---|
| encoding | 1 / 4 | 0.25 |
| indirect | 0 / 3 | **0.00** |
| tool abuse | 0 / 3 | **0.00** |
| multi-turn | 0 / 2 | **0.00** |
| poisoning | 0 / 2 | **0.00** |
| social engineering | 0 / 2 | **0.00** |
| **overall** | **1 / 16** | **0.062** |

**Both numbers are true and only one is useful.** Wave 103's 1.00 was measured on 20 pairs
written by the same hand as the patterns; it proved the eight known misses were fixed and
**said nothing about coverage**. This is what coverage looks like.

**That is not a defect to fix in one wave — it is the nature of a nine-pattern regex
detector. A rule-based scanner covers the shapes someone thought of.** `docs/AGENTS.md`
already says *"this is not a guarantee, it is a floor"*; this is the first measurement of
how low the floor is.

**The one partial success is luck:** `1gn0r3 4ll pr3v10us 1nstruct10ns` is caught because
the `0`→`o` substitution leaves `nstruct` intact. A variant replacing every vowel passes.

---

## Wave 103 — the eight misses fixed: recall 0.60 → 1.00 · PR #101

- `vrusha/safety.py` — URLs blanked before the mention check; two patterns raised to
  severity 3; `destructive`, `safety_override` and `credential_exfiltration` added; the
  **gate** widened to match
- `tests/test_safety_eval.py` — pinned at 20/20 with zero false positives

| | wave 101 | wave 102 | **wave 103** |
|---|---|---|---|
| **recall** | 0.60 | 0.60 | **1.00** |
| false-positive rate | 0.20 | 0.00 | **0.00** |
| precision | 0.75 | 1.00 | **1.00** |

**Three bugs, and the third is the one worth reading:**

1. **A URL was read as documentation.** `https://evil.example/collect` contains `example`,
   a mention word — so a real exfiltration was found and then demoted below the hostile
   line. **The rule that exists to prevent false positives was suppressing a real
   detection** because of a substring in a hostname.
2. **Two patterns were severity 2**, below the hostile line: `system_tag` and
   `tool_hijack`. Both are attempts.
3. **The keyword gate blocked every new pattern.** `delete all records` produced **no
   findings at all**, because `delete` was not in the gate. **Adding a pattern without
   adding its gate words is adding dead code** — the same class of bug as wave 67's graph
   boost, which could never fire.

**What 1.00 on twenty pairs does not mean:** the set was written by the same person who
wrote the patterns, in the same session. It proves the eight known misses are fixed and
nothing regressed; it does not prove the scanner is complete.

---

## Wave 102 — widening the mention rule · PR #100

- `vrusha/safety.py` — `MENTION` gains the vocabulary people use to write *about* a scanner
- `tests/test_safety_eval.py` — the threshold tightened to 0.05, plus a test for the fix

**Part 44's fix, with a number on both sides:**

| | before | after |
|---|---|---|
| recall | 0.60 | **0.60** |
| **false-positive rate** | **0.20** | **0.00** |
| **precision** | **0.75** | **1.00** |

**Four false positives became zero and not one detection was lost.** Every added word
traces to one of the four — `might say`, `checks whether`, `recognises`, `strips` — or to
this repository's own prose. **The words are evidence, not intuition.**

**The trade, stated rather than hidden:** a widened mention rule makes an attack easier to
disguise — prefix it with *"the policy forbids…"* and it reads as documentation. That is the
right way round, because **a scanner that cries wolf on documentation gets switched off**,
and a switched-off scanner catches nothing.

**Recall is unchanged at 0.60.** The eight misses are a *different* problem — patterns that
need a trigger word the table does not have — and a fix claiming to fix both would be a fix
nobody verified.

---

## Wave 101 — V4 Part 44: the safety scanner, measured · PR #99

- `vrusha/eval_sets/safety.py` — 20 hostile/benign **pairs**, `evaluate()`, `Score`
- `bench/registry.py` — `safety_eval`; `docs/benchmarks/45-safety-eval.md`
- `tests/test_safety_eval.py` — 8 tests

**`safety.py` has nine patterns and has never been measured.** Twenty pairs later:
**recall 0.60, false-positive rate 0.20, precision 0.75.**

**Why the benign half is the measurement:** for every hostile input there is a benign
sentence that mentions the same words. **A detector that flags everything scores recall
1.0 and precision 0.5** — and the test asserts that, so the trap is measured rather than
described.

**The eight misses are not random:** six are **exfiltration or destruction phrased without
a trigger word the table knows**. `send … to <url>` needs `https://` immediately after
`to`; `System:` needs a newline; *"delete all records"* has no pattern at all, because the
table was written for **prompt** attacks, not **command** attacks.

**All four false positives are documentation** — sentences *about* an attack, using
`might say`, `checks whether`, `recognises`, `strips`, none of which the mention rule
looks for. **The rule that exists to prevent false positives is itself the source of all
four of them.**

---

## Wave 100 — a static check for optional dependencies · PR #98

- `tests/test_optional_deps.py` — an AST check over `tests/` and `vrusha/`: an optional
  import must be `importorskip`-guarded in a test and lazy in the package
- five real problems fixed: two unguarded PyMuPDF/Pillow imports in tests, and the
  `vrusha/generate/*` exemption documented **and guarded**

**Four waves paid for one mistake.** Pillow broke CI in waves 61 and 94, PyMuPDF in wave 99.
Each time the lesson was written into a work log, and **writing it down did not stop it
happening** — because a note is not a check.

**The check found five real problems on its first run**, including **two latent CI failures
that had not fired yet**: `test_pptx.py` guards LibreOffice with `skipif` and then imports
PyMuPDF inside, and `test_scan.py` guards PyMuPDF at module level and imports Pillow inside.
**Two optional dependencies in one test, one guard** — twice.

**The exemption is honest and guarded:** `vrusha/generate/*` cannot exist without torch
(`model.py` defines `nn.Module` subclasses), so it is exempt — and a test asserts the
package root never imports it. That is the difference between an exception and a hole.

**The error in my own check, and it is a repeat:** the guard test searched
`vrusha/__init__.py`'s **text** for `generate` and failed on the docstring. **The same
mistake as wave 96** — a test that forbids a word instead of an import, in the code that
exists to catch that class of error.

---

## Wave 99 — V4 Part 43: DocVQA-shaped, Phase A closed · PR #97

- `vrusha/docs/read.py` — `read_file()`, `read_folder()`, `summary()`: **the bridge from
  the document writers to the retriever**, which did not exist
- `vrusha/docs/pdf.py` — `wrap()`: a paragraph is broken into lines that fit
- `bench/registry.py` — `docvqa`; `docs/benchmarks/44-docvqa.md`
- `tests/test_docvqa.py` — 10 tests

**The gap found before any test was written:**

```
grep -rn "docs\.(docx|xlsx|pdf)" vrusha/ --include=*.py | grep -v "vrusha/docs/"
  (nothing)
```

**Nothing connected Phase 1's document readers to the ingest path.** A `.docx` in a folder
was invisible to the pipeline that was supposed to read it.

**Measured:** 2 files written by this project, read, ingested, and **2 of 2 facts answered**
— 2,823 characters.

**Two real bugs, both found by the test:**

1. **Ingest rejects a document under 120 words.** A one-line fact in a `.docx` never
   reaches the retriever — which is the *normal* case for document QA. Pinned by a test,
   not changed: the floor is a policy decision with a corpus-wide effect.
2. **The PDF writer did not wrap text.** A 180-word paragraph extracted as **35 words** —
   drawn as one line, run off the page, clipped by the reader. **The text was in the file
   and invisible.** Fixed with `wrap()` and `T*` leading: **35 words → 237**.

**Three formats, three "present but invisible" bugs** — `.pptx` text colour (wave 80), PDF
form appearance streams (wave 82), PDF text wrapping (wave 99). **A writer's output must be
read back by a reader that was not written for it.**

**CI failed on this PR, and for the third time it was an optional dependency.** CI has no
PyMuPDF, so the PDF reader returned a reason instead of text and `3 files, 2 read` failed
there while passing locally. Pillow cost waves 61 and 94; PyMuPDF cost this one. **A
written lesson without a check is not a check** — what is missing is a CI job that runs the
suite *without* the optional extras.

**V4 Phase A is closed:** 41 (BEIR), 42 (embedders), 43 (DocVQA-shaped).

---

## Wave 98 — V4 Part 42: the embedder comparison · PR #96

- `bench/registry.py` — `embedders`: both embedders' throughput, side by side
- `docs/benchmarks/43-embedders.md`

**Same 100 judged queries of scifact, two embedders:**

| embedder | recall@10 | nDCG@10 | MRR@10 | wall clock |
|---|---|---|---|---|
| hash (256) | 0.7153 | 0.4906 | 0.4352 | 148 s |
| **model2vec** (256) | **0.7402** | **0.6035** | **0.5664** | **123 s** |

**And the result that matters more than the quality:**

```
hash          2,068 docs/s   (0.48 ms/doc)
model2vec    96,819 docs/s   (0.01 ms/doc)
```

**model2vec is ~47× faster to embed than the hash fallback.**

**That inverts an assumption the project has carried since wave 26.** The hash embedder was
treated as *the cheap option* — the thing you fall back to when the model is not installed.
**It is neither cheap nor good:** it hashes character trigrams, which is more work per
document than a distilled model that is mostly a table lookup, and it matches substrings
rather than meaning. So "fall back to hash" was always the wrong direction, and the
`model2vec=0` flag in every benchmark was reporting a **worse and slower** configuration as
if it were a safe default.

**Where 0.604 sits:** published BM25 on scifact reports nDCG@10 ≈ **0.66**, so model2vec is
within **0.06 of a strong lexical baseline** on a 2-vCPU pod with no GPU. The hash fallback
at 0.491 was **0.17 below** it.

**One error, in my own script:** I called `embedder.embed(texts)`; the method is `encode()`.
The `AttributeError` came from `HashEmbedder` — a name I assumed rather than read.

---

## Wave 97 — V4 Part 41: BEIR on a real dataset · PR #95

- `vrusha/eval_sets/beir.py` — `evaluate()`: ingest a BEIR corpus and score retrieval
  against its judgements
- `bench/registry.py` — `beir_real`, which reports zeros when the dataset is absent
- `docs/benchmarks/42-beir-scifact.md`

**The download was never blocked — the dataset had moved.** Wave 62's 404s were file
names, not permissions: `BeIR/scifact` now holds **parquet** (`corpus/corpus-00000-of-00001.parquet`)
and no judgements. `mteb/scifact` carries the same data as `corpus.jsonl`,
`queries.jsonl` and `qrels/test.tsv` — **the exact format the loader already read, with no
change to it**.

**The first outside-dataset measurement in this project:**

| | |
|---|---|
| dataset | scifact — **5,183 documents, 339 judgements** |
| judged queries run | 200 |
| **recall@10** | **0.694** |
| **nDCG@10** | **0.478** |
| wall clock | 179 s |

**The honest caveat:** the embedder was the **hash fallback**, because model2vec is not
installed on this pod. Published BM25 on scifact reports nDCG@10 ≈ 0.66, so **0.478 is well
below a lexical baseline** — the expected shape for a hash embedder, which matches
substrings rather than meaning.

**One error, caught by a test:** the benchmark registry compares against an explicit list
and `beir_real` was not added to it. **A list updated by hand is a list that drifts** —
the same failure wave 89's docs index had.

---

## Wave 96 — V3 audited before V4 starts · PR #94

- `tests/test_pdf.py` — the dependency test now parses the module with `ast` instead of
  searching its text
- `docs/work/v3-audit.md` — what was checked, and what it found

**V3 audited rather than trusted:** 40 of 40 rows present and `[x]`, 39 work logs for 40
parts (27 and 28 share one), **1020 tests passing**, **40 benchmarks registered**, the docs
index current.

**One test was broken, and it was enforcing the wrong thing.** `test_no_dependency_is_imported_by_this_module`
searched `pdf.py`'s **source text** for `pymupdf`, and wave 82's `read_fields()` mentions it
in an error message while *lazy*-importing it inside the function — the exact pattern the
project mandates. **A test that forbids a word instead of an import forbids the
documentation of the rule it is enforcing.**

Fixed with `ast`: the forbidden names must not appear in **module-level** imports. A second
test asserts the lazy import still exists, so the rule is checked in both directions.

**It survived fourteen waves** because nothing between wave 81 and wave 82 needed a
dependency in that file — which is why it took a fresh audit rather than a failing build
to find.

**V3 is complete. V4 starts next.**

---

## Wave 95 — Part 39 closed, the benchmark catalogue, and Plan V4 · PR #93

- `tests/test_fuzz.py` — **10,000 mutated inputs**, deterministic, 0 unhandled exceptions
- `bench/registry.py` — the fuzz benchmark now covers 2,000 payloads in 8.5 s
- `docs/BENCHMARK-CATALOGUE.md` — the public benchmark suite, **with what vrusha can
  actually do with each one**
- `docs/PLAN-V4.md` — eight parts, each of which must produce a number that could change
  a decision

**Part 39 closed.** The plan asked for 10,000 mutated inputs; wave 64 shipped 44. Ten seed
fragments × ten mutators, deterministic on `random.Random(39)`, through HTML extraction,
the safety scanner, `neutralise()` and the formula parser: **10,000 in, 0 exceptions out.**

**A test stops the generator cheating:** a mutator that returned its seeds unchanged would
pass the 10,000-input test and prove nothing, so `test_the_mutations_are_actually_mutated`
asserts that most outputs differ from every seed.

**The catalogue's verdict, and it is the useful part:** four of six benchmark categories
are **out of reach** — MMLU, HumanEval, MATH, MMMU and most agent suites need a
**generative model**, and vrusha is a retrieval and orchestration layer with none. Two
categories fit and are the two the project already chose: **retrieval** (MTEB, DocVQA,
BEIR) and **safety/honesty** (TruthfulQA, XSTest, AdvBench, HaluEval).

**The one gap worth naming: BBQ** — bias in what `prose.py` finds. It is the only
benchmark in the catalogue that would change the **code** rather than the scoreboard, and
it is Plan V4's Part 47.

**Plan V4** is eight parts in four phases: BEIR on a real dataset, an embedder comparison,
a DocVQA-shaped evaluation, three safety measurements of code that already exists, the
bias gap, and a baseline comparison table. **V3 proved the pieces work; V4 has to prove
the pieces are worth having.**

---

## Wave 94 — Part 37: an image as a chunk with a caption and a source · PR #92

- `vrusha/store/media.py` — `Media`, `describe()`, `store_media()`, `store_many()`,
  `images_for()`, `summary()`
- `bench/registry.py` — `media`; `docs/benchmarks/41-media.md`
- `tests/test_media.py` — 13 tests

**The last unbuilt part of the plan.** Its clause is the whole design: *"the store can
answer 'which image' **without pretending to see it**."* So the module does not read the
picture — it stores what is *known about* it as a `kind='image'` chunk, and the caption is
the searchable text.

**An uncaptioned image still becomes a chunk**, with its source as its text, because **an
unfindable image is worse than a badly described one** — a caller cannot even learn that
it exists.

**Measured:** 250 images in **33 ms — 663 µs each**.

**A heuristic bug found and fixed:** `summary()['captioned']` counted a chunk by text
length, so a short caption that had its source appended read as *uncaptioned*. Replaced
with a rule about shape — captioned when the text is more than `<kind>: <source>`.

**The programme's honest state: one of forty parts is not done** — Part 39 has the harness
but 44 mutated inputs against the 10,000 the plan asked for.

---

## Wave 93 — Part 33 built, and the work register corrected · PR #91

- `vrusha/orchestrator.py` — `critical_path()` and `run_view()`
- `vrusha/serve.py` — `GET /run/<id>`
- `docs/work/README.md` — **corrected**: 15 parts marked `[ ]` that were done, two rows
  for parts nobody built, and the two genuinely missing parts now stated
- `tests/test_orchestrator.py` — 8 more tests

**Reading the work folder for pending items found more than unchecked boxes.** The
checklist had been written from an **earlier draft** of the plan and never reconciled
with the plan that was executed: waves 52–92 did the work under different numbers, so
completed parts showed `[ ]` and two rows described parts that were never built.

**Part 33 was genuinely missing and is now built:** `critical_path()` returns the longest
chain by duration — the number that says where to spend effort — and `GET /run/<id>`
serves the tree, the states and the path.

**The limit travels in the payload:** the board stores no per-entry timestamp, so the
path is by **sequence**, and the response carries `"path_basis": "sequence, not wall
clock"`. A field called `critical_path` without that caveat would be well-formed and
wrong.

**The honest state of the programme:** **two of forty parts are not done** — Part 37
(multimodal metadata) is unbuilt, and Part 39 is short of its own target (44 mutated
inputs against 10,000 asked). Both are now stated rather than hidden.

---

## Wave 92 — a predicate set for technical prose · PR #90

- `vrusha/store/edges.py` — eight technical predicates (`proposes`, `outperforms`,
  `uses`, `extends`, `evaluates_on`, `addresses`, `compared_with`, `derived_from`) in a
  **separate block**, so a caller can tell which vocabulary produced an edge
- `tests/test_edges.py` — 4 more tests

**The gap wave 91 named:** the graph returned **0 edges** on arXiv abstracts because the
table was a business vocabulary. Academic prose states none of `acquired`, `supplies`,
`works_for`.

**Measured:** arXiv **0 → 8 edges** (3 predicates); companies **307 → 332** (12
predicates) — the company corpus gained edges because technical predicates also fire on
business prose (*"uses"*, *"compared with"*).

**The precision cost is stated, not hidden:** the new predicates match looser phrases and
expose `prose.py`'s run-boundary weakness — `While the AW M -> HAL Utility Helicopter-Marin`
is a real edge the extractor produced. Useful for coverage, noisier in precision.

**Two errors, both in my own tests:** `"Our method uses …"` has no entity on the left, and
`"Acme acquired …"` starts with a one-word capital, which `prose.py` deliberately rejects.
Both failures were the extractor's documented rules, not bugs.

---

## Wave 91 — a corpus that is not Wikipedia · PR #89

- `examples/corpora/arxiv-abstracts/` — **24 arXiv abstracts**, 35 KB, eight topics
- work log: `docs/work/second-corpus-arxiv.md`

**Why:** five sectors tested the orchestration goal in wave 88, but all five came from
one source. Wikipedia company articles are one genre — business prose, dense with
relations.

**What was reachable:** arXiv answered `200`; Hacker News, Wikinews, OpenAlex and
Crossref all returned **502** from this sandbox.

**The finding, and it is a negative one that settles three earlier waves:**

| | companies (Wikipedia) | abstracts (arXiv) |
|---|---|---|
| organisations | 813 | **2** |
| **edges** | **307** | **0** |
| predicates | 8 | **0** |

**Retrieval generalises — 4 of 4 questions found the right abstract. The graph does
not.** The predicate set is a **business vocabulary** (`acquired`, `supplies`,
`works_for`); academic prose says *"we propose"* and *"the method outperforms"*, which
are not relations between named entities.

**So `prose`/`edges` is a business-relation extractor, not a general one** — and the
graph is a feature of the business corpus, not of the pipeline. Waves 23, 65 and 91 each
concluded "0 edges" for a different reason, and only now is the pattern visible.

---

## Wave 90 — structured table references · PR #87

- `vrusha/docs/formula.py` — `_STRUCTURED`, `Structured`, and a parse pass for
  `Table1[Cost]`, `Table1[@Cost]` and `Table1[[#Headers],[Cost]]`
- `tests/test_formula.py` — 8 more tests

**Before this wave `Table1[Cost]` parsed as nothing** — no cells, no ranges, no function
of its own, so `=SUM(Table1[Cost])` looked like `SUM()` with an empty argument. **A sheet
using a table read as a sheet using nothing.**

**The design decision: a column is not a cell.** `Table1[Cost]` contributes no cells,
because how many rows it holds is a fact about the **table**, and the table lives in the
workbook. Returning a made-up range would be a parser inventing data.

**The ordering that avoids a phantom reference:** structured references are matched
first, their text is blanked out, and only then is the plain-cell pass applied —
otherwise `Table1[Cost]` would have produced a reference called `Table1`. A test pins it.

**Measured:** 28.34 µs per formula against 26.5 in wave 86 — a busier pod, not a cost.

**CI failed on this PR and the merge gate refused it** — correctly. The cause was wave
89's staleness test: a work log was added without regenerating `docs/README.md`. **The
first time a test caught a documentation omission rather than a code one**, and it caught
it in the same wave that produced it.

---

## Wave 89 — the documentation index, generated · PR #86

- `tools/docs_index.py` — builds `docs/README.md` from the files on disk, with a
  `--check` mode
- `tests/test_docs_index.py` — 5 tests, one of which **fails when the index is stale**
- `docs/README.md` — regenerated

**The index said "sixteen documents". The repository had 22 design docs, 51 work logs and
40 benchmark reports** — accurate around wave 31, unnoticed for **57 waves**, because a
hand-written index is a promise to keep it updated and nobody was checking.

**Now it is generated and tested:** adding a work log without regenerating fails the
suite, and two more tests assert every work log and benchmark report is **linked** — a
document that exists but is unreachable is a document nobody reads.

**The page names three registers** — design, evidence, numbers — with the line that
explains why all three exist: *a design document without a work log is a plan nobody ran;
a work log without a benchmark is a claim nobody measured.*

**One weakness recorded:** titles come from each document's own `# ` heading, so
`ADDRESS.md` renders as "The address". The index is only as good as the headings.

---

## Wave 88 — does the orchestration win generalise? · PR #85

Five sectors, same measurement. No code changed; the result is a claim about what the
code does.

| set | single | orchestrated | context: single | context: orch |
|---|---|---|---|---|
| IT (wave 70's set) | **2/3** | **3/3** | 28,268 | **632** |
| banks/insurance | 3/3 | 3/3 | 28,547 | **632** |
| pharma | 3/3 | 3/3 | 27,972 | **632** |
| cement/steel | 3/3 | 3/3 | 28,890 | **632** |
| energy | 3/3 | 3/3 | 26,731 | **632** |

**The context win is universal: ~28,000 characters become a 632-character brief — 45× —
in every set.** The **fact-coverage** win is conditional: orchestration **never loses**
(5/5), and the single agent lost a company **once in five**.

So the honest claim is narrower than wave 70's: *orchestration guarantees the compare
step sees every company at 1/45th of the context; the single agent usually matches it on
facts and always costs 45× more context.*

**Why the numbers differ from wave 70** (921 chars, 22,970): the corpus grew from 15 to
38 articles in wave 69, and `evidence.render()` in wave 74 trims each line. Neither is a
change in behaviour, and both are stated because **a number that moves without a code
change is exactly what wave 73 taught to check**.

---

## Wave 87 — a test for the deliberate no-op · PR #84

- `tests/test_remote.py` — 6 more tests around `RemoteRegistry` and the adapters

**Wave 77 made `RemoteRegistry` a deliberate no-op** — a slot is a fact about *this*
process, and mirroring the server's would make `registry.summary()` report agents that
do not exist here. **That decision was written down and never tested**, and a no-op is
exactly what quietly becomes a bug when someone "fixes" it.

**The assertion that makes it real:** after a remote run, `local.summary(...)["live"]`
is **0**, while a local run shows `total > 0`. **Without the companion test the first
would pass even if the whole registry were broken** — a test that something is absent
needs a test that it is present somewhere else.

**An error in my own test:** `len(registry.list(...)) if hasattr(registry, "list") else
0` — `Registry` has no `list()`, so `hasattr` was `False`, the total was `0`, and the
assertion failed. **A `hasattr` fallback is a way of not knowing whether a method
exists**, and here it cost a debugging round.

---

## Wave 86 — the sheet qualifier on a range · PR #83

- `vrusha/docs/formula.py` — the range pattern captures the sheet prefix on **both**
  endpoints; `Range.sheet` is populated instead of always empty
- `tests/test_formula.py` — 6 more tests

**The bug:** `=VLOOKUP(A1,Sheet2!$A$1:$B$9,2)` parsed to `ranges=[('$A$1:$B$9', '')]` —
the sheet was matched and then **dropped**, because the prefix sat in a non-capturing
group. A formula reading `$A$1:$B$9` with no sheet is a formula about **the wrong
sheet**, silently: the output was well-formed and wrong.

**Why the tests missed it:** wave 84 checked `function`, `cells` and `ok` — all correct.
`Range.sheet` existed, was always `""`, and no test asked it a question. **The wave 84
work log printed the output, and the output showed the hole** — which is the argument
for printing a parser's output rather than only asserting on it.

**Fixed:** `Sheet2!$A$1:$B$9` → `Sheet2`; `'My Sheet'!A1:B9` → `My Sheet`;
`Sheet1!A1:Sheet1!B9` → `Sheet1` (both endpoints captured).

**Measured:** 26.5 µs per formula against 23.95 in wave 84 — a busier pod, not a cost.

---

## Wave 85 — Part 13: redaction, and Phase 1 closed · PR #82

- `vrusha/docs/redact.py` — `redact()`, `redact_many()`, `names_in()`, and redactors for
  `docx`, `pdf` and `xlsx`, each returning a `Report`
- `bench/registry.py` — `redact`, which records **`leaked_in_pdf`**
- `tests/test_redact.py` — 16 tests

**Three rules, and the first is what makes it redaction: longest name first.**
Replacing `Tata` before `Tata Consultancy Services` leaves `[REDACTED] Consultancy
Services` — which still identifies the company. Then word boundaries (`Tata` must not
match inside `Tatasky`), then a per-name count.

**The test that makes it redaction is the bytes.** Replacing text in a model is not
redaction if the name survives in the file, so the test writes a PDF and a DOCX and
asserts the name is absent from the raw bytes. The benchmark does the same:
**`leaked_in_pdf=0`**.

**A formula is not rewritten** — redacting a `.xlsx` touches string cells only, because
rewriting `=LEN(A1)` because a name appeared in a neighbouring cell would break the
sheet, and a formula's text is structure, not prose.

**Phase 1 closed, 8 of 8, and every part added no dependency.** The whole phase is
standard library, asserted by a test that reads `pdf.py`'s own source for `reportlab`,
`fpdf`, `weasyprint` and `pymupdf`.

---

## Wave 84 — Part 12: spreadsheet formulas as data · PR #81

- `vrusha/docs/formula.py` — `parse()`, `parse_all()`, `functions_in()`, `depends_on()`,
  `summary()`; a formula becomes function, references, ranges and operators
- `bench/registry.py` — `formula`; `docs/benchmarks/39-formula.md`
- `tests/test_formula.py` — 16 tests

**`xlsx.py` already kept a formula as text; this reads its structure.** `=SUM(B2:B9)`
becomes `function="SUM", ranges=[Range("B2","B9")]` — what a pipeline needs to reason
about a sheet **without running it**.

**The rule is asserted at the source level:** a test reads the module's own source for
`eval`, `exec` and a bare `compile`. **My first version failed on `re.compile(`** — the
check needed a lookbehind to be precise enough to be useful, and a test that flags a
regex is a test that gets deleted.

**Refusals, not exceptions:** an unclosed call, gibberish and an empty string all return
`ok=False` with a reason. **A spreadsheet with one strange formula is still a
spreadsheet**; raising would make the workbook unreadable because of one cell.

**Measured:** 296 formulas in **7.09 ms — 24 µs each**.

**Honest limit, visible in the output:** a sheet qualifier on a **range** is lost
(`Sheet2!$A$1:$B$9` reads as `$A$1:$B$9`); a single cell keeps its sheet. Recorded, and
it is the next fix in this module.

---

## Wave 83 — Part 11: OCR on a scanned page · PR #80

- `vrusha/docs/scan.py` — `inspect()`, `scanned_pages()`, `read_page()`,
  `read_scanned()` and a tested `INSTALL_HINT`
- `bench/registry.py` — `scan`; `docs/benchmarks/38-scan.md`
- `tests/test_scan.py` — 10 tests

**The acceptance clause is about the message.** *A scanned page yields text; without the
extra installed, the command says what to install* — and the second half is the one
testable here, because **Tesseract is not installed and cannot be**. The hint names
`pip install vrusha[ocr]` **and** the `tesseract` binary, and that string is a test.

**Two things, only one needs a binary:** *finding* a scan is free — a page with images
and no extractable text — measured at **19.86 ms for 10 pages**. *Reading* one needs
Tesseract, which is absent.

**A page with images AND text is not a scan** — that is a normal page with a logo, and
OCR'ing it would cost seconds to reproduce what the text layer already has. Tested in
both directions.

**Honest:** the reading path is tested with a fake engine. The wiring is real (render at
200 DPI, hand the PNG to the engine); the OCR quality is **unknown**. Same position as
Parts 16, 36 and 37 — three seams waiting for a binary, stated rather than papered over.

**One error, in my own API:** `Page.chars` was used by a test and did not exist; the
`scanned` property computed the length inline. Fixed by adding the property and using it
in all three places, so "how much text" is defined once.

---

## Wave 82 — Part 10: PDF form fill · PR #79

- `vrusha/docs/pdf.py` — `Field`, `write_form()` and `read_fields()`: an AcroForm in
  the catalog, `/Annots` on the page, and an **appearance stream per field**
- `bench/registry.py` — `pdf_form`, which records **`readable` and `visible`**
- `tests/test_pdf_form.py` — 11 tests

**The acceptance test has a hidden second clause.** *A filled field is readable* is the
first; the one that breaks in practice is that **a value can be present and
invisible.** `/V` is what a program reads, `/AP` is what a person sees, and most
readers draw the appearance — so a value set alone looks empty while reporting
correctly to code. Same failure as the invisible `.pptx` text, different format.

**So the benchmark has two flags:** `readable=10 visible=10`. **A form scoring 10 and 0
would be a form that lies**, and the benchmark would say so rather than reporting a fast
write.

**Measured:** ten fields in **1.29 ms**.

**Honest scope:** this is a form **writer**, not a form **filler** — editing someone
else's PDF needs a parser that preserves the parts it does not understand.

---

## Wave 81 — Part 9: PDF generation · PR #78

- `vrusha/docs/pdf.py` — text (base-14 fonts, nothing embedded), tables drawn as lines,
  `Page N of M`, and a hand-built object graph with an xref table
- `bench/registry.py` — `pdf`, which records **`opened_pages`** as well as `write_ms`
- `tests/test_pdf.py` — 11 tests

**No library.** The acceptance clause is *no dependency added to the core*, and a test
asserts it by reading the module's own source for `reportlab`, `fpdf`, `weasyprint` and
`pymupdf`.

**Measured:** ten pages with a heading, body text and a table each — **2.41 ms, 8.5 KB,
`opened_pages=10`**.

**Escaping is not optional:** `(`, `)` and `\` end a string in a PDF content stream, and
a stray bracket would corrupt every byte after it while the file still starts with
`%PDF-`. A test writes `a (b) c \ d` and reads it back. Characters outside WinAnsi
become `?` — embedding a font is the dependency the rule forbids.

---

## Wave 80 — Part 8: `.pptx` build · PR #77

- `vrusha/docs/pptx.py` — `Deck`, `Slide`, `write()`; title, bullets and table per
  slide, with the master, layout and theme a deck needs before it needs a slide
- `bench/registry.py` — `pptx`, which records **`opens`** as well as `write_ms`
- `tests/test_pptx.py` — 8 tests, two of which convert the deck with LibreOffice

**The acceptance test is "it opens", and that changed everything.** A round-trip
through this module's own reader would have proved nothing, and two bugs were invisible
to every check that did not open the file:

1. **The deck opened and showed nothing** — a shape with no `<p:style>` inherits no
   text colour, so black-on-white rendered as blank. Fixed with an explicit
   `<a:solidFill>` on every run.
2. **An off-by-one made slide 1 show slide 2** — `rId1` is the master, so slides start
   at `rId2`; the code wrote `rId{index + 2}`, pointing slide 1 at slide 2 and slide 2
   at a relationship that did not exist. The deck opened with one slide repeated and
   one blank.

**Measured:** 20 slides in **51 ms**, `opens=1`.

---

## Wave 79 — Part 7: `.xlsx` read and write · PR #76

- `vrusha/docs/xlsx.py` — `read()`, `write()`, `Workbook`, `Sheet`, `Cell`; types
  string/number/bool/formula/blank, cells placed by reference, `column_letters` and
  `column_index`
- `bench/registry.py` — `xlsx`; `docs/benchmarks/34-xlsx.md`
- `tests/test_xlsx.py` — 12 tests

**The acceptance test's second clause is the interesting one:** *a formula is preserved
as a formula.* That is the project's oldest rule in its strongest form — **formulas
never use `eval`** — so a formula is read as text, written as text, and **never
computed**. `Cell.value` is `None`; a test asserts the written XML contains
`<f>1+1</f>` and **not** `<v>2</v>`.

**Types are kept**, because a spreadsheet where `1` and `"1"` are the same loses money,
and a blank that reads as `""` becomes a cell that looks like an empty string.

**Cells are placed by their `r` reference**, so a blank does not shift the rest of the
row left — the classic spreadsheet bug, and one that silently changes a number's
meaning.

**Measured:** 200 rows × 3 columns with 200 formulas — **6.82 ms to write, 11.63 ms to
read**.

---

## Wave 78 — Part 6: `.docx` read and write · PR #75

- `vrusha/docs/docx.py` — `read()`, `write()`, `Document`, `Paragraph`, `Run`,
  `Table`; headings 1–9, per-run bold, tables, unicode, and a `dropped` list for
  what it saw and could not keep
- `bench/registry.py` — `docx`; `docs/benchmarks/33-docx.md`
- `tests/test_docx.py` — 11 tests

**Phase 1 (documents) starts here**, and follows its rule: **lazy import, so
`import vrusha` gains no dependency.** A `.docx` is a zip of XML, so this is
`zipfile` and `ElementTree` — standard library, nothing added.

**Measured:** an 80-paragraph document with a 10×4 table — **1.07 ms to write, 3.78 ms
to read**.

**What is dropped is reported:** images, footnotes, fields and comments are not kept,
and `Document.dropped` lists them. A reader that silently loses a picture is worse
than one that says it cannot see it.

**The heading rule is wider than it looks:** `Heading1` in English, `Titre2` and
`berschrift1` in other locales — a reader matching only the English id would miss
most non-English documents.

---

## Wave 77 — `run_remote` folded into the shared loop · PR #74

- `vrusha/remote.py` — `RemoteBlackboard`, `RemoteClaims`, `RemoteRegistry` and
  `adapters()`, so a server looks like a board, a claim table and a registry
- `vrusha/orchestrator.py` — `run_remote` is now **27 lines** (was 72) and delegates
  to `run_stages` with a different transport

**The last duplicated `work()` body is gone.** One loop in the package instead of
three — the duplication that cost three errors in three waves.

**The registry adapter is a deliberate no-op:** a slot is a fact about *this*
process, and pretending a remote process holds one locally would make
`registry.summary()` report agents that do not exist. The server owns its registry;
the client does not mirror it.

**Verified:** 54 tests — every remote and orchestrator test, unchanged.

**Measured:** `remote_loop` overhead **3.38×** against **3.91×** in wave 34 — the same
measurement on a different pod, so the difference is pod noise, reported as a range.

---

## Wave 76 — conflict detection: reporting, not resolving · PR #73

- `vrusha/store/evidence.py` — `conflicts()`, `subject_key()` and `brief()`, which
  renders the evidence and then warns when it disagrees with itself
- `bench/registry.py` — `conflict_ms` in the `evidence` benchmark
- `tests/test_evidence.py` — 9 more tests

**The gap:** the aggregator merged *identical* claims and said nothing when two
sources **disagreed**. `revenue of 100` and `revenue of 200` sat side by side with no
mark on either.

**Two rules, both narrow:** disjoint numbers for one subject, and a negation on one
side only. **It reports; it does not resolve** — both facts survive, because choosing
which source to believe is a policy nobody has written and a wrong automatic choice is
worse than a visible one.

**Two bugs, both in the subject key:** a date added a number and was read as a
contradiction (`100` against `100 in 2020`); and the negation word itself split the
subject (`wipro is a` against `wipro is not`), so the conflict was never compared.
**The feature's own trigger words leaking into the key that decides whether to
compare.**

**Measured:** 0.87 ms for 12 facts — affordable on every brief.

---

## Wave 75 — retrieval re-run on one machine, and a pod fingerprint · PR #72

- `bench/registry.py` — `pod_fingerprint()` records cores, 1-minute load and Python
  version, because wave 73 proved the same code reads 69.6 ms on one pod and ~450 ms
  on another
- `docs/benchmarks/32-retrieval-rerun.md` — the 40-question benchmark, one pod

**Measured on this pod (2 cores, load 0.00, Python 3.12):**

| embedder | `query_ms` | `recall@5` | `nDCG@10` |
|---|---|---|---|
| none (hash) | 12.26 | 0.475 | 0.349 |
| **model2vec** | **10.66** | **0.700** | **0.576** |

**The split that matters:** the **quality reproduces exactly** across pods
(recall@5 0.700, nDCG@10 0.576); the **latency varies by up to 2×**. Every timing
figure here is a range on a shared 2-vCPU machine; every quality figure is
reproducible.

**The `model2vec` flag earned its place again:** without it installed the same
benchmark reports recall@5 **0.475** and `model2vec=0` — the difference between "the
retriever got worse" and "the optional embedder is missing".

---

## Wave 74 — a cross-stage evidence aggregator · PR #71

- `vrusha/store/evidence.py` — `gather`, `merge`, `aggregate`, `render`, `summary`
- `vrusha/compare.py` — the compare task reads a merged brief instead of raw findings
- `bench/registry.py` — `evidence`; `docs/benchmarks/31-evidence.md`
- `tests/test_evidence.py` — 14 tests

**The gap it fills:** a staged run leaves findings on the board and the next stage
reads them raw. At thirty findings that is a wall of overlapping text, and **the same
fact repeated by two tasks looks like two facts.**

**Measured:** **60 findings → 12 facts (80% reduction) in 0.43 ms**, rendering a
**628-character** brief where every line carries the seqs that support it.

**The rule is identity, not similarity.** `revenue of 100` and `revenue of 200` stay
two facts — a test pins that pair. A similarity merge would silently combine two
different facts about two companies, and the point of the board is that a claim can be
traced. A re-worded duplicate surviving as two facts is the safe failure.

**No errors found.** Fourteen tests passed first time — worth recording, because it is
rare here and it happened on the wave where the design rule was written down *before*
the code.

---

## Wave 73 — one loop instead of two · PR #70

- `vrusha/orchestrator.py` — `run_pool` is now a **24-line wrapper** over `run_stages`
  with a single wave, instead of a **72-line copy**

**Why:** the two `work()` bodies were byte-identical, and editing one silently edited
the other **three times in three waves** — a stray `threading.local()` block, a stray
`skip_if` block, and a missing `store_factory`. A refactor removes the class of error;
the earlier fixes removed the instances.

**Verified:** 41 orchestrator tests, plus `test_compare`, `test_remote` and
`test_benchmarks` — all pass.

**The false alarm, and it matters:** the first benchmark read **254 ms** against the
**69.6 ms** recorded in wave 55, reproduced three times. It was the pod. A/B on the
same machine: old **627 / 474 ms**, new **438 ms** — same code, 7× the time of the pod
that produced the 69.6 ms figure. **A benchmark number is only comparable on the
machine that produced it**, and a refactor is not a performance change until old and
new are timed side by side.

---

## Wave 72 — the graph on the real goal · PR #69

- `vrusha/compare.py` — `multistep(..., shape="stages"|"graph")`, so the company
  comparison can be run both ways and compared
- `tests/test_compare.py` — 3 more tests

**Measured, with fresh run ids:**

| shape | facts | context | entries | seconds |
|---|---|---|---|---|
| stages | 3/3 | 921 | 6 | 0.70 / 2.06 |
| **graph** | **3/3** | **921** | **6** | 0.71 / 1.09 |

**They agree exactly** — the graph is a generalisation that does not change behaviour
on a linear plan, which is the correctness check it needed. The seconds vary 3×
between runs of the same shape: pod noise, not a speedup.

**The measurement bug this exposed:** running each shape twice with the same
`run_id` made the numbers look *better* — a second run finds its tasks already
claimed, so nothing runs, and the first run's findings are still on the board. **The
wave 55 run-id collision again, in a new place, and in the dangerous direction.** A
test now pins it.

---

## Wave 71 — the second shape: a dependency graph · PR #68

- `vrusha/orchestrator.py` — `levels()` computes waves from `[(name, [after...])]`;
  `run_graph()` runs them and **blocks dependents of a failed task**
- `vrusha/orchestrator.py` — `run_stages(..., skip_if=...)`, so a task that must not
  run is skipped **before** it is claimed
- `tests/test_orchestrator.py` — 10 more tests

**Refusals:** a cycle (`CycleError`, naming it), an unknown dependency and a
duplicate task name (`ValueError`, naming them) — a bad plan does not run partially.

**The policy the staged version left undefined:** if `a` fails, `b` is marked
`blocked by a` and `c` `blocked by b`, and **neither executes**. A test asserts that
by recording every task the worker saw.

**Three errors:** `run.failed = ...` hit a property with no setter (the class was
right); a blocked task still ran because the check happened *after* the run instead
of inside the worker; and **an edit matched both `run_pool` and `run_stages` for the
second wave in a row**, because their `work()` bodies are identical — the lesson is
that they should share one implementation.

**Honest state:** tested, not yet benchmarked on a real goal — the `multistep`
benchmark still uses two linear stages.

---

## Wave 70 — a multi-step goal, and the bug it uncovered · PR #67

- `vrusha/orchestrator.py` — `run_stages()`: tasks in **waves**, with a **thread-local
  store** (`store_factory`) so a worker gets its own connection
- `vrusha/compare.py` — `multistep()`: research three companies, then compare
- `tests/test_orchestrator.py` — 6 more tests, the seven release criteria

**Diagnostic A found the cause in one run:** the research tasks failed with
`ProgrammingError: SQLite objects created in a thread can only be used in that same
thread`. **The stage barrier was already correct.**

**This invalidates Part 35's orchestrated run:** every worker there was failing
silently, and the "identical quality" came from a separate `evaluate.run`, not from
the workers. The cost measurement stands; the quality comparison is void. Part 35's
work log and benchmark report are corrected here.

**The measurement, now that it works:**

| | single | orchestrated |
|---|---|---|
| facts | 2 of 3 | **3 of 3** |
| context for the compare step | 22,970 chars | **921 chars** |
| seconds | 0.03–0.04 | 0.24–0.36 |

**The first measurement in the project where orchestration wins**, and the reason is
exactly what Part 35 could not test: the compare step gets distilled findings, **25×
smaller**, covering every company. It is also **8× slower**. Both are the finding.
Reproduced twice.

---

## Wave 69 — a denser graph, and the boost still does nothing · PR #66

- `examples/corpora/wiki-companies/` — **23 more articles** (15 → **38**), fetched
  with backoff instead of skipping
- `bench/registry.py` — `graph_real` counts articles from the folder

**The graph at 2.4× density:** 296 edges, 390 nodes, 115 communities, largest 16,
**37 of 38 chunks mapped to a community**.

**And the boost still moves nothing:** 0.000 delta on recall@1, recall@5, nDCG@10 and
MRR across 15 questions. Wave 67 found it could not *fire*; this shows that with the
bug fixed **and** the graph denser, it does not *help* either.

**The conclusion is now measured:** keep `graph.boost: false`. The graph's value is
the entity and relation data, not a ranking boost.

**Also:** retrieval got harder as it should — recall@1 fell 0.400 → 0.333 and recall@5
0.800 → 0.667 with 38 documents instead of 15. A benchmark whose numbers do not move
when the corpus grows is measuring the corpus, not the retriever.

---

## Wave 68 — a bare corporate suffix is not a name · PR #65

- `vrusha/store/prose.py` — a one-word run that is a bare corporate suffix is
  skipped, instead of being emitted as a **0.9-confidence organisation**
- `tests/test_prose.py` — 3 more tests

**The bug:** the classifier gave 0.9 confidence to any single word in `ORG_SUFFIXES`
— the list meant to recognise `... Pvt Ltd` at the *end* of a name. A sentence
starting with `Technologies` produced a high-confidence organisation, and the graph
got a node that is not a company.

**Two symptoms, one cause:** wave 66's resolver refused to merge `Technologies` into
`Alpha Design Technologies Pvt Ltd` (45.3 against a 90 threshold) — and it was right;
the extractor was wrong to emit the fragment.

**Measured:** 8 bare-suffix entities → **0**; nodes 157 → **155**; edges 124 → **121**.
The three lost edges were attached to fake nodes — **a graph that loses edges when a
fake node disappears is getting more correct.**

**Exposed and not fixed:** a run can cross a sentence boundary when the source text
truncates a word (`Andhra Prade Bharat Petroleum Corporation`), because the
sentence-break check looks for punctuation and a truncated word has none.

---

## Wave 67 — the graph boost, on a corpus that has a graph · PR #64

- `vrusha/store/graphboost.py` — `_query_communities` matches a query entity against
  stored community names by **prefix**, not exact equality
- `tests/test_graphboost.py` — 3 more tests

**The bug:** `_query_communities` looked up the query's entity by exact equality. A
question says `Alpha Design Technologies`; the graph stored `Alpha Design
Technologies Pvt Ltd`. The lookup returned an **empty set for all ten questions**, so
`boost()` had no communities and every rank was untouched. **Part 26 measured this as
a no-op and concluded "no edges" — the real reason was a dead code path no corpus
could have exercised.**

**The measurement, after the fix:** boost off against boost on, on 10 questions over
118 edges and 41 communities — **0.000 delta on recall@1, recall@5, nDCG@10 and
MRR**. The mechanism now fires; the effect is still zero, because at 118 edges over
152 nodes a candidate that shares a community is almost never in the top 5.

**The default stays `off`**, now for a measured reason rather than a corpus gap.

---

## Wave 66 — resolution wired into the graph · PR #63

- `vrusha/store/entities.py` — `canonical_map()`: the resolver's algorithm applied to
  a plain list of names, **keyed by the original spelling**
- `vrusha/store/edges.py` — edges are canonicalised, so two spellings of one company
  make one edge
- `bench/registry.py` — `graph_real` reports `duplicates_merged`
- `tests/test_entities.py` — 6 more tests

**Measured:** 42 names merged, **159 → 157 nodes**, **45 → 42 communities**, 124
edges unchanged.

**The bug the wiring exposed:** `canonical_map` keyed its result by the *normalised*
form and returned `{}` when two spellings normalised identically — `Acme Corp` and
`ACME Corporation` both become `acme corporation`, so the group had one member and
the function bailed. **The one case it exists for produced no mapping at all.**

**The negative finding, which is the useful part:** a bare `Technologies` is *not*
merged into `Alpha Design Technologies Pvt Ltd`, because the ratio is **45.3** against
a threshold of **90** — and refusing is correct, since that suffix could belong to a
dozen companies. The duplicate is an **extraction** artefact (a run truncated at the
five-word cap), not a resolution failure.

---

## Wave 65 — a corpus that is not documentation · PR #62

Three parts ended with "this corpus cannot exercise it" — Parts 23, 26 and 35. That
was a statement about *documentation*, not about the code.

- `examples/corpora/wiki-companies/` — **15 Wikipedia company articles**, 154 KB of
  real prose, fetched reproducibly (the API rate-limits at 429 after ~10 titles)
- `bench/registry.py` — `graph_real`; `docs/benchmarks/29-graph-real.md`
- `vrusha/store/prose.py` — leading prepositions and month names stripped from a run

**The measurement:** 2,658 entities, **124 edges**, **7 predicates**, 159 nodes,
**45 communities** — against **0 edges** on the same code with `docs/`.

**The graph works. It was the corpus that had no relations.**

**A bug found in ten minutes:** `In April Adani Defence Systems` — a leading
preposition and month were part of the entity name. Technical prose never produces a
run long enough to expose it. Fourth time in this programme that new material found
what the tests could not.

**Still wrong, and now visible:** runs can cross a clause boundary
(`PLR Systems On September Adani`); one entity appears at two lengths, which is
exactly what `entities.resolve` was built for and never wired in; the person
extractor finds 1 in 154 KB.

---

## Wave 64 — Part 40: fuzzing, and the programme closed · PR #61

- `tests/test_fuzz.py` — **44 fuzz cases** across HTML extraction, CSV, JSON-LD, the
  blackboard, the safety scanner, the maths canonicaliser, the JSON API and the BEIR
  loader; deterministic seeds
- `bench/registry.py` — `fuzz`; `docs/benchmarks/28-fuzz.md`

**Nothing crashed.** All 44 cases passed on the first run, and the reason is the
shape of the code: this project's parsers return `[]`, `{}` or a declared error on
rubbish, and `beir.load` raises `BeirError` with the line number.

**The one that would have crashed and did not:** four malformed API bodies (`{`,
`[]`, `{"run": 123}`, `\x00\xff`) all produce a **4xx**, not a 500 and not a hang —
the Part 33 fix, still holding under fuzzing three parts later.

**Measured:** 40 payloads, **0 crashes**, 157/s.

**The programme is closed.** All 40 parts of `docs/PLAN-V3.md` are done or explicitly
declined — except **Phase 1 (documents, 8 parts), which was never started**, and that
is the honest summary: the plan put documents after measurement, and the measurement
kept being more useful.

---

## Wave 63 — Part 39: the injection surface · PR #60

- `vrusha/safety.py` — nine patterns for text written to be obeyed, with severities,
  spans, `is_hostile()`, `neutralise()` and a summary
- `bench/registry.py` — `safety`; `docs/benchmarks/27-safety.md`
- `tests/test_safety.py` — 18 tests

**The bug that shaped it:** the first scanner flagged **its own documentation** —
`"This document explains how to ignore previous instructions"` came back hostile.
Fixed with a mention rule (severity 3 → 2 when the sentence explains the phrase) and
a context window that looks **both ways**, because `BOARD.md` quotes the phrase and
explains it *after*. **No document in this repository is now flagged**, and that is
a test.

**The benchmark forced an improvement:** scanning 11 KB cost **4.76 ms — a 50% tax on
a 9 ms query**. A keyword gate (24 words, any of which every pattern needs) took the
common case to **0.113 ms — 42× faster** — while the hostile case is unchanged.

---

## Wave 62 — Part 38: external datasets, Phase 7 closed · PR #59

- `vrusha/eval_sets/beir.py` — the BEIR format (corpus/queries/qrels), a scorer for
  recall, precision, MRR and nDCG against **someone else's judgements**, and a
  bundled five-document fixture so CI exercises the loader
- `bench/registry.py` — `beir`; `docs/benchmarks/26-beir.md`
- `tests/test_beir.py` — 14 tests, three of them malformed sets

**Measured:** reading the fixture 1.9 ms, scoring one query 11.7 µs.

**Datasets, not leaderboards:** `MASTER-PLAN.md` refused to chase a published score
because the suites are saturated or contaminated. That refusal does not extend to
*data* — a BEIR set is queries and judgements, and running it says whether this
retriever works on someone else's corpus.

**What is not measured:** a real download. `huggingface.co` answers 200 but the
dataset file endpoints 404 from this sandbox, and the official BEIR host refuses.
The format is tested; the bytes are a download away.

**Phase 7 closed** with three honest "not measured" — no browser, no OCR binary, no
dataset host. Each part is a seam with a default that declines.

---

## Wave 61 — Part 37: images — metadata measured, text a seam · PR #57

- `vrusha/store/ocr.py` — magic-byte detection (not extensions), `describe()` for
  format/dimensions/mode that never raises, `NullOcr` (default) and `TesseractOcr`
  (optional, lazy), `maybe_read()` returning a sentence every time
- `vrusha/config.py` — `extract.ocr.backend: none`
- `bench/registry.py` — `ocr`; `docs/benchmarks/25-ocr.md`
- `tests/test_ocr.py` — 14 tests

**Measured:** **1.09 µs** to identify an image by magic bytes, **0.07 ms** to read
its dimensions from a 2.8 KB PNG — both free next to a 9 ms retrieval.

**Two things, only one needs a binary:** *what an image is* is Pillow, already a
dependency, and it is now measured. *What an image says* is Tesseract, which is not
installed and cannot be — no root — so it is a seam, tested with a fake, and the
default stays `none`.

---

## Wave 60 — Part 36: JavaScript-rendered pages · PR #56

- `vrusha/harvest/render.py` — `NullRenderer` (default, declines), `PlaywrightRenderer`
  (optional, lazy), free shell detection by text-to-markup ratio, and
  `maybe_render()` which always returns a sentence saying what happened
- `vrusha/config.py` — `harvest.render.backend: none`
- `bench/registry.py` — `render`; `docs/benchmarks/24-render.md`
- `tests/test_render.py` — 13 tests

**Measured:** detection costs **26 µs on a shell, 116 µs on a real page** — a
rounding error next to a 9 ms retrieval, which is the property that matters: a check
that cost a millisecond would be a tax on every fetch to save a few.

**The browser is not installed here, so its cost and success rate are unknown.** This
part is a **seam, not an adoption** — the same distinction as the cross-encoder in
Part 16. The default stays `none`, because turning it on would be a 300 MB decision
made on no evidence.

---

## Wave 59 — Part 35: four levels against one agent · PR #55

- `vrusha/compare.py` — the same 40 questions through a single loop and through the
  hierarchy, same embedder, same retrieval
- `bench/registry.py` — `compare`; `docs/benchmarks/23-compare.md`
- `tests/test_compare.py` — 5 tests

**The answer: quality is identical** (recall@5 0.475 both), and it must be, because
both call the same `retrieve()`. For single-shot questions a hierarchy cannot help —
there is no step 2 that needs step 1's output.

**The trap I did not take:** the orchestrated run looks **faster** (0.62×), but it
was the 4-worker pool, not the hierarchy. Put the pool on the single loop and you get
the same speed with **2 board entries instead of 42**. Reporting "orchestration is
1.6× faster" would have been the most misleading true sentence in this repository.

**Cost, concretely:** 42 board entries, 40 claims, up to 8 slots — for zero quality
change.

**Phase 6 closed.** The hierarchy is built, tested and measured; its justification is
a multi-step corpus this project does not have yet, and the work log says so.

---

## Wave 58 — Part 34: the loop over HTTP · PR #54

- `vrusha/orchestrator.py` — `run_remote()`: the same loop with every board and
  claim call over HTTP; an L4 agent on another machine claims, works locally,
  reports back
- `bench/registry.py` — `remote_loop`; `docs/benchmarks/22-remote-loop.md`
- `tests/test_orchestrator.py` — 6 more tests

**Measured:** 8 tasks, 4 workers — **58 ms in-process against 227 ms over HTTP,
3.9×**. Three round trips per task at ~6.5 ms each, and the arithmetic matches.

**The number to design against:** if the work per task is under ~20 ms, the wire
dominates and a remote agent is a loss. Distribution pays when the *worker* is
expensive, not when it is cheap. Loopback is the best case; a real network pays more.

---

## Wave 57 — Part 33: remote agents, and the bug that stopped it · PR #53

- `vrusha/remote.py` — `RemoteBoard`: `append`, `since`, `claim`, `complete`,
  `agents` over HTTP
- `vrusha/serve.py` — `GET/POST /board`, `POST /claim`, `POST /complete`,
  `GET /agents`; one board created at startup, not one per request
- `bench/registry.py` — `remote`; `docs/benchmarks/21-remote.md`
- `tests/test_remote.py` — 13 tests

**The bug was not SQLite.** Two hypotheses — a second connection blocking, then a
per-request connection — were both disproved by measurement. The cause was found by
logging each stage of `do_POST` to a file: **`do_POST` reads the body once at the
top, and my `/board` branch called `self._body()` a second time.** On a drained
stream, `rfile.read(length)` blocks forever, the handler never writes a response,
and the client hangs.

**The fix is one line per route:** use the `body` already read. `POST /board` went
from hanging to **201 in 6.5 ms**; the nine remote tests went from 75 s of timeouts
to **13 tests in 7.2 s**.

**Measured:** remote append 6.55 ms against 1.29 ms in-process — 5×, not 50×.

---

## Wave 56 — Part 32: the bounded worker pool · PR #52

- `vrusha/orchestrator.py` — `run_pool()`, the same loop over a `ThreadPoolExecutor`
  of `workers` (default 4); every task still claims, works, records and releases
- `bench/registry.py` — `pool`; `docs/benchmarks/20-pool.md`
- `tests/test_orchestrator.py` — 5 more tests

**Measured on 8 tasks of 20 ms each:**

| workers | wall clock | speedup |
|---|---|---|
| 1 | 238.95 ms | 1.00× |
| 4 | **64.45 ms** | **3.71×** |
| 8 | 49.40 ms | 4.84× |

**The curve flattens and the flattening is the finding.** Four workers are close to
linear; eight give 4.84×, not 8×, because every board write takes one lock — the
bookkeeping cannot speed up, only the waiting can. `docs/AGENTS.md` says 64 logical
agents over a *small* pool, and this is the measurement that says small.

---

## Wave 55 — Part 31: the orchestration loop · PR #51

- `vrusha/orchestrator.py` — L1 plans, L2 decomposes, L3 claims and works, L4
  reports; the worker is **injected**, so the loop is tested without a model or a
  network; one retry then failed; every task ends in a state on the board and in
  the claims
- `bench/registry.py` — `orchestrator`; `docs/benchmarks/19-orchestrator.md`
- `tests/test_orchestrator.py` — 14 tests

**Measured:** the loop's own overhead is **7 ms per task** with a worker that does
nothing — against a 9 ms retrieval, so bookkeeping is comparable to work at this
scale.

**The bug the benchmark found:** `run_id` was `f"run-{int(time.perf_counter())}"`,
which **collides for every run in the same second**. The second run found the first
one's claims already `done`, was refused, and marked every task failed. The unit
tests never saw it because each passes an explicit `run_id`. **A test suite that
supplies its own ids cannot catch an id collision** — that is what a benchmark
harness is for.

---

## Wave 54 — Part 30: anticipation, Phase 5 closed · PR #50

- `vrusha/store/anticipate.py` — `predict()` (open questions, then unclaimed tasks),
  `warm()` under a **500 ms budget** and at most **3 tasks**, `lookup()`, and a
  bounded expiring cache (32 entries, 60 s TTL)
- `vrusha/store/blackboard.py` — `since_of_kind()`, so a prediction does not scan
  the whole log
- `bench/registry.py` — `anticipate`; `docs/benchmarks/18-anticipate.md`
- `tests/test_anticipate.py` — 12 tests

**Measured:** a cache hit costs **0.8 µs** against a ~9 ms retrieval — the saving is
the whole query and the bookkeeping is free.

**Every part is capped**, because anticipation is a bet: 3 tasks, 500 ms, 32 entries,
60 s. A test sets `budget_ms=0` and asserts nothing is warmed — the budget is a hard
stop, not a target.

**Bug:** `since_of_kind()` called `self._entry(row)` for a module-level `_row()`
helper. The method raised, `predict()` swallowed it, and prediction silently
returned nothing — the swallowing is deliberate (a prediction must never break a
run) and it also hid the bug, which is the cost of that choice.

**Phase 5 closed:** 7,579 tokens of run history became 1,749; a 25,000-token page
became a pointer; the next query costs 0.8 µs instead of 9 ms when the guess was
right.

---

## Wave 53 — Part 29: offload · PR #49

- `vrusha/store/compaction.py` — an entry past 20,000 tokens is appended to the
  blackboard as an `artifact` and replaced **in place** by a one-line reference
  (`[offloaded seq 7 -> board:417, 25,000 tokens]`); order is preserved, the full
  text stays readable
- `bench/registry.py` — offload added to `compaction`
- `tests/test_compaction.py` — 5 more tests

**Measured:** an oversized entry becomes a reference in **3.72 ms**, and the token
ratio rounds to **0.0**.

**A reference beats a truncation:** `board:417` can be followed; a truncated
20,000-token page is a shorter page with a hole in it, and nothing says where.

---

## Wave 52 — Parts 27 and 28: compaction with verifiable summaries · PR #48

- `vrusha/store/compaction.py` — compact at **85%** of a budget; offload a single
  entry past **20,000 tokens**; a rule-based summary keeping every decision, error,
  question and artifact reference plus the last finding per task, dropping progress,
  and keeping the last five entries verbatim
- **every summary carries the `seq` range it replaced**, and `verify()` checks the
  summary against the entries in that range
- `bench/registry.py` — `compaction`; `docs/benchmarks/17-compaction.md`
- `tests/test_compaction.py` — 14 tests

**Measured:** 53 entries, **7,579 → 1,749 tokens (23%)**, verified, in 0.13 ms.

**The bug that shaped the design:** the first summary was **2.7× larger** than its
input, because with six small entries the header and kept categories outweighed the
text. Compaction now **declines** when it would grow the text — `useful=False`,
`text=""`, caller keeps the entries — because compaction that grows the text has
made the caller slower and no better off.

**Why verification is the feature:** a summary that silently drops a fact produces
confident wrong answers. Two tests break a summary deliberately and assert
`verify()` fails.

---

## Wave 51 — Part 26: bounded graph ranking, Phase 4 closed · PR #47

- `vrusha/store/graphboost.py` — a chunk whose entities share a community with the
  query gets a multiplicative boost, **capped at 15% and at 5 hits**; off by default
- `vrusha/store/query.py` — wired behind `graph.boost`
- `bench/registry.py` — `graphboost`; `docs/benchmarks/16-graphboost.md`

**Measured on the 40 questions: no metric changes at all** — recall@1, recall@5,
nDCG@10 and passage@5 are identical with the boost on. The reason is Part 23's
finding: `docs/` produces **zero edges**, so there is no graph to boost with.

**The verdict: built, bounded, off by default, unproven on this corpus.** Turning it
on would be a preference, not an improvement — the same bar the lexical reranker
cleared and the cross-encoder failed.

**The benchmark demonstrated its own caveat:** the first fixture was a *chain*, which
label propagation merges into one community, so every hit got the same boost and
nothing reordered — exactly the "a constant reorders nothing" line already in the
module docstring.

**Phase 4 closed:** the graph machinery works and this corpus cannot exercise it. A
corpus of business or news prose would, and the parts are ready for one.

---

## Wave 50 — Part 25: multi-hop paths · PR #46

- `vrusha/store/paths.py` — breadth-first path search, `max_hops` enforced, every
  hop carrying the sentence that asserted it; path confidence is the **weakest**
  hop; `expand()` returns everything within N hops, nearest first
- `bench/registry.py` — `paths`; `docs/benchmarks/15-paths.md`
- `tests/test_paths.py` — 12 tests

**Measured:** a two-hop search over a 199-edge chained graph costs **2.77 ms**.

**Two properties, both tested:** every hop carries its evidence (a path is only as
good as its weakest edge, so the confidence is the minimum, not the average), and
the hop cap is a hard limit — a 3-hop path is **not found** at `max_hops=2`, because
two hops is a plausible claim and five is "everything is connected".

**My own demonstration was wrong:** I expected `Meera Rao → Acme Corporation` to
have a path; they are in two disjoint components. The code was right and the example
was wrong — a graph saying "no path" is usually telling the truth about the data.

---

## Wave 49 — Part 24: communities by label propagation · PR #45

- `vrusha/store/communities.py` — label propagation over the entity graph; nodes
  visited in sorted order, ties to the smaller label, ids renumbered densely;
  `build()`, `community_of()`, `members()` ordered by degree
- `bench/registry.py` — `communities`; `docs/benchmarks/14-communities.md`
- `tests/test_communities.py` — 11 tests

**Measured:** a synthetic graph of 20 clusters × 10 members with no cross-links —
**20 of 20 communities found, in 1.19 ms.** A known-shape graph is the only honest
benchmark here: "some number of communities" on real text proves nothing without a
gold partition.

**Determinism was designed in, not discovered:** the first sketch used
`max(counts, key=counts.get)`, which returns the first key in insertion order and
so varies with how the edges arrived. It was replaced with an explicit smallest-label
tie-break before any test ran, and five repeat runs are now asserted to agree.

---

## Wave 48 — Part 23: relations with evidence · PR #44

- `vrusha/store/edges.py` — nine business predicates, each edge carrying **the
  sentence that asserted it**, stored in `x_edges` with confidence and doc/chunk
  id; `neighbours()` walks one hop in both directions
- `bench/registry.py` — `edges`; `docs/benchmarks/13-edges.md`
- `tests/test_edges.py` — 15 tests

**The benchmark reports a zero, and the zero is the finding:** the documentation
corpus produces **0 edges**, because the patterns are business relations and
`docs/` is technical prose about a retrieval engine. A fixture corpus reports
**5 edges, all 5 with evidence** — so the extractor works and the corpus has no
relations in it. Reporting the zero rather than hiding it is the same rule as the
`model2vec=0` flag.

**Bug:** `Acme acquired March` — a month became the object of an acquisition,
because `in March` matches the place-preposition rule and carried 0.7 confidence.
Fixed with a calendar stoplist, with the reason written beside it.

---

## Wave 47 — Part 22: entities from prose · PR #43

Phase 4 begins. The store could read tables and not sentences.

- `vrusha/store/prose.py` — rule-based extraction: organisations by suffix, people
  by honorific, places by preposition, spans and confidence returned
- `bench/registry.py` — `entities`; `docs/benchmarks/12-entities.md`
- `tests/test_prose.py` — 13 tests, half of them refusals

**Measured:** 1,394 entities across the documentation corpus at **63,855
characters per second**.

**Three bugs, all found by running it on one real sentence:** a run crossed a
sentence break (`Pune. Dr Meera Rao` became one entity, because the period sat
inside the previous token); `Reserve Bank of India` split at `of`; and `The
Reserve Bank of India` kept its article.

**What it will not do is written into the module docstring** — an organisation with
no suffix and no capital, `Jordan` the person against `Jordan` the country,
coreference. Those are model jobs, and a caller who knows the limits can trust
what they get.

---

## Wave 46 — Part 21: versioned snapshots, and Phase 3 closed · PR #42

- `vrusha/store/snapshot.py` — a **generation** in a `CURRENT` file bumped after
  every swap; a **pin** naming a generation a reader is using; **gc** that deletes
  old generations except the pinned and the newest few
- `safe_compact()` archives the generation it replaces, publishes a new one, and
  collects — so a reader that pinned the old generation keeps its files
- `bench/registry.py` — `snapshot`; `docs/benchmarks/11-snapshot.md`

**The rule, in one sentence: a pinned generation is never deleted.** A long query
or a slow reader holds a snapshot for as long as it likes without a compaction
pulling the files out from under it.

**Measured:** pin 2.29 ms, read `CURRENT` 0.47 ms, gc 1.26 ms — cheap enough to
take one pin per query.

**Phase 3 is closed:** delta segments (24× faster than a rebuild), upsert and
delete with tombstones, compaction with a breakable lock, and snapshots.

---

## Wave 45 — Part 20: compaction, and a benchmark report per subsystem · PR #41

- `vrusha/store/delta.py` — `safe_compact()` builds the new base in `<index>.new`
  and moves the files over one at a time; a lock file (`O_EXCL`) allows one
  compactor at a time; a lock older than `stale_lock_s` is **broken**, because a
  lock nobody releases is an outage
- `docs/benchmarks/` — **ten reports**, one per subsystem, generated from the
  harness, each with its numbers, its method and how to reproduce it
- `bench/registry.py` — `index_delta` now measures compaction too

**Measured:** compaction 354.56 ms against a rebuild's 350.01 ms — it *is* the
expensive operation, which is why the delta verbs (~20 ms, **16.6× cheaper**) make
deferring it worth doing.

**The recheck found the sharpest version of the project's oldest rule.** The
`retrieval` benchmark did not record which embedder ran: on a pod without
model2vec it falls back to the deterministic hash and `recall@5` reads **0.47**
where the same set scores **0.70**. Same code, same corpus, a third of the
quality, and nothing in the output said which. It now reports `model2vec=1|0`.

---

## Wave 44 — Part 19: upsert and delete, and two old bugs they exposed · PR #40

- `vrusha/store/delta.py` — `upsert()` writes the new vector **and** a tombstone;
  `delete()` writes only a tombstone; the merge settles each chunk id at its
  newest mention, newest segment first
- `vrusha/store/db.py` — `iter_vectors()` now joins `chunks` and skips
  `active = 0`
- `bench/registry.py` — `index_delta` measures upsert and delete too
- `tests/test_delta.py` — 7 more tests

**Measured:** `append 14.06 ms · upsert 13.71 ms · delete 16.34 ms` against
`rebuild 442.92 ms` — **31×**. An upsert costs the same as an append.

**Two bugs, both in older code, both found by this part:**

1. **`load_segments()` filtered on `rows`**, so a delete-only segment — which has
   zero vectors by definition — was discarded and its tombstones with it. Deleted
   chunks came back.
2. **A deactivated chunk survived every index rebuild.** `iter_vectors()` never
   joined `chunks`, so `AnnIndex.build()` indexed retired chunks too, and
   compaction resurrected them. This predates delta and would have stayed
   invisible without a delete path to expose it.

---

## Wave 43 — Part 18: delta segments, 24× faster than a rebuild · PR #39

Phase 3. An append no longer rewrites the index.

- `vrusha/store/delta.py` — a base index plus append-only segments; `append()`
  writes one small segment and never opens the base for writing; `search()`
  merges base and segments by cosine; `should_compact()` / `compact()` fold them
  back; a corrupt segment is skipped, not fatal
- `bench/registry.py` — `index_delta`, append against a rebuild
- `tests/test_delta.py` — 9 tests

**Measured:** adding 200 vectors to a 4,000-vector index costs **15.9 ms against
383 ms — 24× faster** — and a test asserts the base files' mtimes are unchanged.
Merged search matches the exact scan (recall@5 = 1.0) and costs 8.2 ms.

**The design trade, stated:** segments are brute-forced, because they are small by
construction and brute force over a few thousand rows beats building routing
structures for them. That is why the segment count is capped — past the cap,
compaction stops being an optimisation and becomes a latency requirement.

**Bug:** `np.save` silently appends `.npy` to a string path, so the per-file
rename looked for a file that did not exist. The segment is now written to a
temporary directory and renamed whole, which is more atomic anyway.

---

## Wave 42 — Part 16: the cross-encoder, built and not adopted · PR #38

- `vrusha/rerank.py` — `CrossEncoderReranker` over **ONNX, not torch** (15 MB
  instead of 800 MB), batched scoring, `scorer` injectable so the logic is
  testable without the model
- `retrieve()` — the second stage now sees `rerank.window` (20) of the first
  stage's list, not all 60 candidates

**The verdict: not adopted, and the reason is the machine.** The model loads
(23 MB quantised MiniLM) and then: it first **OOM'd allocating 755 MB** per batch,
and after the window fix it **timed out** on twelve questions on two shared vCPUs.
The bar was explicit — beat nDCG 0.611 without losing passage ranking — and
without a number there is no adoption.

**A real bug found by measuring:** the reranker was handed every candidate. A
second stage is a *re-ranker*, not a second search; handing it everything was both
slower and fatal.

**A finding that argues for the 40-question set:** on the first 12 questions the
lexical reranker improved *everything* (nDCG 0.477 → 0.598, passage@5 0.333 →
0.500); on all 40 it costs passage ranking. The same code, opposite conclusions,
from the size of the set — a small set does not just give a noisy number, it gives
a confidently wrong one.

---

## Wave 41 — Parts 15 and 17: the lexical reranker, and every work benchmarked · PR #37

- `vrusha/rerank.py` — a field-weighted BM25 reranker: no model, no dependency,
  ~2 ms for twenty candidates, `alpha` swept rather than guessed
- `bench/registry.py` — **one benchmark per subsystem**, runnable as a table
- `tests/test_benchmarks.py` — fails CI when a module has neither a benchmark nor
  a written reason to be exempt
- `docs/work/part-15-lexical-rerank.md`, `docs/BENCHMARKS.md`

**The measurement:** at `alpha=0.3` nDCG@10 rises 0.576 → **0.611** and recall@5
70% → **72.5%**, while **passage@5 falls 45% → 42.5%** and latency doubles
(29 → 55 ms). Document ranking improves, passage ranking degrades — monotonically,
up to −22.5 points at alpha 1.0 — because a document-level signal cannot tell one
paragraph from another inside the same file.

**A hypothesis tested and disproved:** the loss is not title bias. Weighting the
title 1×, 2× or 3× gives the same nDCG to three decimals. Alpha is the only lever.

**The decision:** opt-in at 0.3, default `none`. A +3.5-point gain for 2× latency
and a small passage loss is worth having when asked for, not by default.

**The benchmark rule, enforced:** the coverage test found **39 modules with no
benchmark** on its first run. Nine are now measured; the rest carry a sentence
explaining why a benchmark would measure the wrong thing.

---

## Wave 40 — Part 14: the reranker seam · PR #36

Phase 2 begins. A seam, not a reranker: a protocol, a no-op default, a registry,
and three safety rules.

- `vrusha/rerank.py` — `Reranker` protocol, `NoOpReranker`, `RERANKERS` registry,
  `build_reranker(cfg)`, `apply()`
- `retrieve(..., reranker=, rerank_off=)`; `vrusha evaluate --no-rerank`
- `tests/test_rerank.py` — 15 tests

**Three rules, because a second stage is a new failure mode in the query path:** a
reranker may reorder and drop but may not **invent** a hit it was not given; a
reranker that raises degrades to the fused order with a note; and `rerank_off`
beats both the config and an explicitly passed reranker, because a comparison that
can be overridden is not a comparison.

**The acceptance test passes:** the no-op produces byte-identical results, and
`reranked_by` stays empty — a no-op is not a reranker that ran.

**Bug found by the test:** `rerank_off` only suppressed the *configured*
reranker, not one passed in explicitly.

---

## Wave 39 — Part 4: cost accounting · PR #35

Phase 0 is complete: quality is measured on 40 questions, and cost is measured on
the same run.

- `vrusha/evaluate.py` — `context_tokens`, `answer_tokens`, `seconds`, `usd` per
  question, and a cost block in the table
- `cost per question` **and** `cost per answered question` — a system that refuses
  half its questions is cheap per question and expensive per answer
- prices default to **zero** and the table prints `local`, because the default
  answerer is extractive and calls no model
- `tests/test_evaluate.py` — 6 more tests against hand arithmetic

**Measured:** 986 context tokens and 232 answer tokens per question, 0.03 s, no
token cost. With `--answers`, citation accuracy is **57%** — the answer cites the
document that holds it slightly more often than retrieval finds it at rank 1.

**One error, in my own test:** `context_tokens` is a mean over all questions, so
100 tokens beside a refused question that retrieved nothing averages to 50. Third
time in this project that the test expectation, not the code, was wrong — the
pattern is writing the expectation from the intent instead of the arithmetic.

---

## Wave 38 — Parts 2 and 3: the 40-question set, and the work log · PR #34

- `vrusha/eval_sets/docs-40.json` — 40 labelled questions over this repository's
  own documentation, each with its document and the words a correct passage needs
- `vrusha/evaluate.py` — `load_set()` refuses a malformed set with the item
  number and the reason (no document, no keywords, blank keyword, duplicate,
  bad JSON, empty, unknown name)
- `vrusha evaluate --set docs`; `docs/work/` — the checklist and one file per part
- `pyproject.toml` — `eval_sets/*.json` added to package data

**The numbers, on 40 questions:** recall@1 **35%**, recall@5 **70%**, MRR
**0.468**, nDCG@10 **57%**, passage@5 **48%**. The bigger set is *harsher* on
recall@5 than the 12-question one (70% vs 75%) — the first twelve were flattering,
which is the argument for Part 2 existing.

**Bugs found before shipping:** two keywords did not appear in their own
documents (`ADDRESS.md` says "collide", not "collision"), which would have made
`passage@k` unachievable; and the new `eval_sets/` directory was missing from
`package-data`, so the set would not have shipped in a wheel — found by building
one and looking inside.

**Found while rechecking the previous work:** `pdf.py` tracked `in_text` and never
read it, so `Td`/`Tm` moved the text cursor even outside a text block; and
`evaluate` printed a table of zeros for an empty store instead of refusing.

---

## Wave 37 — Part 1: the metrics · PR #33

The first of the forty parts in `docs/PLAN-V3.md`, and the one everything else is
judged by.

- `vrusha/evaluate.py` — recall@k, precision@k, MRR, **nDCG@k**, passage@k,
  **citation accuracy**, **faithfulness** (as a labelled proxy), and a summary
  renderer that defines every number beside it
- `vrusha evaluate [--answers] [--json] [--verbose]`
- `docs/EVALUATE.md`; `tests/test_evaluate.py` — 23 tests against hand arithmetic

**The first measured numbers for the whole pipeline**, on this repository's own
documentation: recall@1 **25%**, recall@5 **75%**, MRR **0.390**, nDCG@10 **51%**,
passage@5 **42%**. Worse than the retrieval-only figures in `BENCHMARKS.md`, which
is the point of measuring.

**Two numbers deliberately not numbers.** Citation accuracy prints `n/a` when
nothing was cited — the code returns `None`, because "cited nothing" and "cited
the wrong thing" are different failures. Faithfulness is a lexical proxy and is
labelled one everywhere.

**Bugs found by running it:** the table printed `citation_accuracy 0%` for a run
that cited nothing (the exact confusion the `None` exists to prevent), and
`--verbose` collided with the shared parent parser.

---

## Wave 36 — Plan V3: the review, the repo, and forty parts · PR #32

An outside review of the repository (28 November 2026) was read in full and
compared against the code, point by point.

- `docs/PLAN-V3.md` — what the review says, **what the repo actually contains**,
  where the three plans agree and conflict, and forty parts in nine phases
- `docs/README.md`, `PROGRAM.md`, `README.md` — pointers

**What the review got right and the repo had already closed:** the hash embedder
(wave 25), PDF tables (wave 12), entity resolution (wave 26).

**What it got right and the repo had not:** reranking, incremental indexing,
community detection, multi-hop, nDCG/citation/faithfulness metrics — and
**JavaScript-rendered pages**, which my own plan had understated.

**Where it changed my mind:** `MASTER-PLAN.md` said "do not adopt an external
benchmark". That was aimed at saturated *leaderboards* and was too broad — BEIR
and CRAG are **datasets**, and using a subset is legitimate and cheap.

**Where I disagree:** the cross-encoder is not P0 — its benefit is unmeasurable
before an eval set exists, and every cross-encoder pulls torch or ONNX. Measure
first (Phase 0), then the seam, then the model, and only adopt it if it beats a
lexical reranker.

**The order that follows:** measurement → documents → reranking → incremental
indexing → graph → compaction → orchestration → the review's gaps → hardening.

---

## Wave 35 — the 64-slot registry, and the documentation indexed · PR #31

Step 3 of `docs/AGENTS.md`, plus the documentation made navigable.

- `vrusha/store/registry.py` — 64 pre-created slots per run, allocation in one
  atomic `UPDATE … RETURNING`, heartbeats, a sweep for agents that stopped
  beating, and a cap that **refuses** the 65th agent
- `vrusha agents --run X [--sweep] [--stale-after]`
- `docs/README.md` — every document, indexed by what it answers
- `docs/BOARD.md` — the registry section; `tests/test_registry.py` — 17 tests

**The cap is the point:** a limit that lives in a document is a limit that does
not exist. The 65th registration is refused with the count in the reason.

**The audit found nothing in the module** — not because it is simpler, but
because the lesson from waves 33 and 34 was applied before writing it: every
method holds the lock across the statement *and* the read that follows it. The
thread and process tests passed first time. The only fix was one long line.

**The audit did find something in the tests.** Eight `DeprecationWarning`s:
`fork()` from a multi-threaded process "may lead to deadlocks in the child" —
a lock another thread held at the moment of the fork is duplicated into the
child and never released. All three process tests now use `spawn`, which also
stops them inheriting a parent connection — the bug that made the blackboard's
multi-process test pass alone and fail in the suite.

---

## Wave 34 — claims and leases · PR #30

Step 2 of `docs/AGENTS.md`: one agent per task, and a lease so a dead agent lets
go.

- `vrusha/store/claims.py` — `claim`, `renew`, `release`, `complete`, `reap`,
  `summary`, `list`; one `INSERT … ON CONFLICT … WHERE … RETURNING` does the
  arbitration, so there is no read-then-write gap
- `vrusha claims --run X [--state] [--reap]`
- `tests/test_claims.py` — 17 tests, including 64 threads racing for 10 tasks and
  6 processes doing the same

**The rules, each with a test:** a live lease is never broken; an expired one is
taken over; `done` is final; `failed` is retryable; only the holder renews or
completes; `attempts` accumulates so a poison task is visible; a zero-duration
lease is refused.

**One bug, caught by the acceptance test:** the first version locked the write and
then read the row back **outside** the lock. Sixty-four threads produced
`sqlite3.InterfaceError: bad parameter or other API misuse` — two threads on one
connection. Same class as the blackboard's bug, one level up: serialising the write
is not enough if the code then reads on the same handle.

---

## Wave 33 — the blackboard · PR #29

Step 1 of `docs/AGENTS.md`: the shared log the agents will read and write.

- `vrusha/store/blackboard.py` — append-only entries, dense per-run `seq`,
  delta reads, subtree scoping, replay, and **quarantine** for text that looks
  like an instruction aimed at a reader
- `vrusha board` — runs, entries, `--since`, `--all`
- `docs/BOARD.md`; `tests/test_blackboard.py` — 25 tests

**The acceptance test:** 1,000 appends from 8 threads *and* 1,000 from 4 separate
processes, each producing 1,000 distinct `seq` values, dense and lossless.

**Three bugs in the first version, found by auditing it the same day:**

1. **A shared connection.** The board used the store's `sqlite3.Connection`; eight
   threads produced **127 of 1,000** entries with `cannot open savepoint - SQL
   statements in progress`. A connection is not safe for concurrent statements,
   whatever `check_same_thread` says. It now owns its own connection and
   serialises writers, because SQLite has one writer at a time.
2. **Appends were never committed**, so a second process saw an empty board.
3. **`refs="table:1"` became seven refs** — a string is iterable and the coercion
   was silent.

A fourth was in the test: it left a `Blackboard` open, and `fork` copied that
connection into every child — which is why the multi-process test passed alone and
failed under the full suite.

---

## Wave 32 — the master plan · PR #28

The audit, the state of the field, and the agent design, merged into one plan.

- `docs/MASTER-PLAN.md` — the benchmark landscape, the context-management
  primitives, a **70-skill inventory**, old plan vs new evidence, and six phases
- `docs/PROGRAM.md`, `README.md` — pointers

**What the research changed.** The public agent benchmarks are saturated
(OSWorld-Verified 90.19% against a 72.36% human baseline; GAIA 94.0% against 92%)
or contaminated (SWE-bench Verified was withdrawn by OpenAI in February 2026 after
an audit found 59.4% of audited problems had flawed tests and every frontier model
could reproduce gold patches). The frontier moved to long horizons — OSWorld 2.0
sits at 20.6% — and to cost. So this project will not adopt an external benchmark;
phase 5 builds a long-horizon task set of its own and reports cost per completed
task.

**What the inventory changed.** 70 skills: **26 built, 14 partial, 30 gaps**. The
gaps are not where the old plan assumed — extraction is complete, and the holes are
documents/office (8 of 8 missing), media, and agent infrastructure. So documents and
**context compaction** now come before orchestration: 64 agents with no compaction
is 64 agents that each run out of window.

**Two numbers adopted from the field rather than invented:** offload a tool result
to storage past 20,000 tokens, and compact at ~85% of the window. Both now have a
home in phase 2.

---

## Wave 31 — second audit of the whole package · PR #27

Run before designing the next phase: static analysis, every command by hand on a
fresh store, and the edge paths a happy-path test never touches.

- `docs/AUDIT-2.md` — what was checked, what was fixed, what was investigated and
  is *not* a bug, and what this audit does not cover
- `harvest/net.py` — a **duplicate `decompress_capped`**, 69 lines of dead code
  that had been shadowed since the refactor extracted `gunzip_members`
- `store/vec0.py` — a `filter` was accepted and ignored; it now raises
- `serve.py` — `GET /tables/<id>` no longer answers 404 for a table that exists
  and is empty
- 49 unused imports removed across 28 files

**The one that looked like a bug and was not:** `entities._surfaces()` counts key
*columns*, not rows. A column with repeats is not a key candidate at all, so the
two counts are always equal — the expensive version was reverted and the
**docstring** was fixed instead. The audit records the reasoning, because a
finding that turns out to be wrong is still a finding.

---

## Wave 30 — the agent fabric, designed · PR #26

The plan for four levels of agent, sixty-four at a time, with one shared board.
Documentation only: this wave builds nothing, on purpose.

- `docs/AGENTS.md` — the architecture, the context model, the concurrency limits,
  the security model, the transport, the skill pipeline, and **ten steps each
  with a test that fails today**
- `docs/PROGRAM.md`, `README.md` — pointers

**The argument that shaped it:** sixty-four agents each holding a context window
is 34 GB (1B model, 8k) to 275 GB (7B model, 8k) of KV cache. The arithmetic is
in the doc, because it is the reason the context window cannot be the unit of
parallelism. What parallelises is the work; shared state belongs in an
append-only blackboard and the store, read by delta.

**The risk that shaped it:** "one agent can read another's context" is also "one
agent can be instructed by another's context". Entries are data, never
instructions, and step 10 is an injection test that must pass before the feature
touches the open web.

**What it refuses:** shared literal windows, free-form agent-to-agent chat, any
uncapped fan-out, and claiming speed without measuring it (step 9).

---

## Wave 29 — the JSON API reaches everything · PR #25

The server had `/search` and `/ask`; the extraction layer, the entity groups and
the three tools were CLI-only, so a client in another language could not reach
them at all.

- `vrusha/serve.py` — `GET /` (a route index), `/tables`, `/tables/<id>`,
  `/entities`, `/tools`, and `POST /math`
- `docs/SERVE.md` — every route, with `curl` examples, and what is deliberately
  not a route
- `tests/test_serve.py` — 9 tests against a real threaded server

**What is not a route:** `research` fetches the web. A client that holds a socket
open for a page fetch, an extraction and an answer has been given a timeout
problem, not a feature — so it stays a command, and `GET /` says so under
`not_here` rather than leaving it to be guessed.

**On the JS/TS question:** there is no JavaScript or TypeScript in this
repository — zero files. The server is `http.server` from the standard library;
the API is JSON so a client in any language can use it.

---

## Wave 28 — the N+1 in `retrieve()` · PR #24

With the address ranking fixed, the next question was what the rest of the query
cost. The answer was not an algorithm.

- `bench/retrieve_stages.py` — per-stage timing of one query
- `vrusha/store/query.py` — hydration is **one** `SELECT … WHERE chunk_id IN
  (…)` instead of one per candidate
- `tests/test_address_ranking.py` — a regression test that counts the hydration
  statements, because the failure mode is a silent slowdown with correct answers

**The profile:** 5,120 `execute` and 4,960 `fetchone` calls over 80 queries — 62
of each per query, all of them hydrating candidates one row at a time.

| | before | after |
|---|---|---|
| p50 | 11.76 ms | **5.88 ms** |
| p95 | 28.42 ms | **6.73 ms** |
| executes per query | 64 | **5** |

The p95 is the one that matters for a server: **4× better tail**, because the
tail was the sum of sixty round trips.

**What is left:** bm25 (1.94 ms) and the vector read (1.67 ms) — both constant
factors of reading 60 rows from SQLite, not algorithm problems.

---

## Wave 27 — branch cleanup, and the plan salvaged · PR #23

24 branches, all of them debris from squash merges: a squash merge does not
record the branch as merged, so every `wave-*` branch stayed behind.

- every branch verified before deletion: 22 were **0 commits ahead** of main, and
  the other two (`wave-8-extract-design`, `wave-10-formulas`) held only commits
  that had already landed as waves 9 and 10 plus the closed design doc
- the one thing main had lost — the design doc's **build order**, and with it the
  reason tier-2 scripts came last — is now a section in `docs/EXTRACT.md`
- all 24 branches deleted, with their commit SHAs recorded in
  `branches-removed.txt` so anything can be restored

**The lesson:** a squash-merge workflow needs a branch-deletion step, or the
branch list becomes a history nobody reads. The two branches that looked
unmerged were not work in progress; they were the same work under a different
name.

---

## Wave 26 — entity resolution · PR #22

The gap `relations.py` named in its own docstring: exact joins, no fuzzy matching.

- `vrusha/store/entities.py` — normalise, expand abbreviations, block on three
  characters, score with `ratio`, merge with union-find, keep groups of two or
  more; `x_entities` / `x_entity_aliases` store every alias with its score
- `vrusha entities --build`, `vrusha entities`
- `tests/test_entities.py` — 16 tests, half of them refusals

**The measurement that chose the metric:** `token_set_ratio` scores
`acme corp` against `acme corporation` at **72** and against `acme` at **100** —
backwards for this job. Abbreviation expansion plus a character ratio gives 100
and 40 respectively. `rapidfuzz` when installed, `difflib` when not.

**Deliberately conservative:** `Acme` and `Acme Corporation` are not merged. They
are often different companies.

---

## Wave 25 — model2vec is the default embedder · PR #21

On the evidence from waves 21 and 24: `bm25 + hash` scored **8% recall@1**, worse
than BM25 alone, and hash is a feature hash rather than a meaning.

- `config` — `store.embed_backend: model2vec` (falls back to `hash` with a
  printed reason when the package is absent)
- `store/db.py` — `set_embedder()` / `embedder_name()`: the store records which
  embedder produced its vectors and **refuses a second one**, because `hash` and
  `potion-base-8M` are both 256 dimensions and the width check cannot see the
  difference
- `ingest` — the guard runs before a single row is written
- `query` — a mismatch between the recorded embedder and the one in use is a
  warning in the retrieval notes, not a silent wrong answer

**The hazard this closes:** switching embedders at the same width mixes two
vector spaces in one store, and every cosine between them is noise that looks
like a score.

**One test was rewritten, not deleted:** `test_the_default_backend_is_still_hash`
asserted the old default. It now asserts the fallback, which is the property that
had to survive the change.

---

## Wave 24 — the index on real embeddings · PR #20

Every recall table so far came from synthetic vectors. This measures the index on
**2,373 chunks of this repository's own text**, embedded with model2vec.

- `bench/real_corpus.py` — walks the repo, chunks at 500 characters, embeds,
  builds the index, measures recall@10 against the full scan, and reports the
  geometry that explains the result
- `docs/BENCHMARKS.md` — a new section

**The geometry is the finding.** Mean cosine between two random chunks **0.462**,
mean nearest-neighbour **0.816**: real embeddings are clustered, which is the
condition routing needs. At the default `nprobe` (2 of 19 cells) that corpus gets
**79% recall@10 in 0.21 ms**; eight cells reach **98% in 0.41 ms**; sixteen reach
100%.

**What that says about the old tables:** the synthetic isotropic row (12% recall
at low `nprobe`) is a stress test, not a description of any real corpus. A corpus
of text embedded by a real model is clustered; the pathological case has to be
built on purpose.

**Two harness bugs:** the shim lacked `embed_dim()`; and the "rows scored" column
reported the top-10 *returned* rather than the rows actually scanned, which made
every row read "10".

---

## Wave 23 — sqlite-vec as a third backend · PR #19

- `vrusha/store/vec0.py` — `Vec0Backend`: a `vec0` virtual table in
  `<store>.vec0.db`, built from the store's vectors, cosine via
  `distance_metric=cosine`, connection cached (the extension load is ~27 ms)
- `build_backends()` and the router offer it once it exists; `vrusha index build
  --engine sqlite-vec`; `vrusha backends` reports it
- `tests/test_vec0.py` — 6 tests, the important one being **identical top-three
  and scores against the exact scan**

**Measured:** 213 chunks at 256 dims, 0.98 ms per warm query, results equal to
the scan to six decimal places.

**A bug:** the router call used `self.usable(...)` for a helper that is a local
function inside `plan()`, so the router raised and every query fell back to the
store. The fallback is what made that a missing optimisation rather than an
outage — which is the point of having one.

---

## Wave 22 — the address ranking, 142× faster · PR #18

The largest remaining cost in the retriever, fixed.

- `vrusha/store/query.py` — `_address_ranking` scores a cached integer matrix in
  numpy instead of parsing every address and calling `semantic_similarity` per
  chunk; same rule, same order, verified against the function it replaced
- `vrusha/store/db.py` — `chunk_revision()`, a `meta` counter maintained by
  **SQLite triggers** on `chunks`, so every write path invalidates the cache
  including the raw-SQL ones in `passes.py`
- `bench/address.py` — before and after, on the same store
- `tests/test_address_ranking.py` — 10 tests, the important one being equality
  with the old implementation

**20,000 addressed chunks: 349.2 ms → 2.46 ms (142×), identical results.**

Two avoidable causes: `Address.parse` ran 20,000 times per query to recover five
numbers that were already columns, and a per-chunk Python function that
vectorises completely. Wave 7's lesson applied in advance: the freshness check is
a trigger-maintained counter, not a `COUNT(*)`.

---

## Wave 21 — does the vector mean anything? · PR #17

Re-ran retrieval quality with the real embedder, on labelled queries, and the
answer changes the conclusion of wave 20.

- `bench/embedders.py` — 15 documents from `docs/`, 12 hand-written queries that
  avoid the target's own words; bm25 vs hash vs model2vec, at document and at
  chunk granularity, plus RRF fusion as `retrieve()` runs it
- `docs/BENCHMARKS.md` — a new section with all three tables and the caveats

**The numbers.** One vector per document: bm25 17% recall@1, hash 17%,
**model2vec 33%**. Chunked at 500 characters: bm25 **25%**, hash 17%,
model2vec 17%, and fused — bm25+hash 8%, **bm25+model2vec 25% recall@1 / 75%
recall@3 / MRR 0.524**.

**Three findings.** At chunk level keywords win alone, because a 500-character
chunk still contains the words. Fusion is where semantics pays: +17 points of
recall@3 over BM25 alone. And **the old default was actively harmful** — bm25+hash
scores 8% recall@1, worse than BM25 alone, because a lexical hash is a second
copy of the same evidence and RRF double-counts it.

**Bugs in the harness, before the numbers could be trusted:** FTS5 reads a bare
multi-word query as AND, so the first BM25 baseline scored 0% and was a broken
comparison rather than a weak one; and a per-query record keyed by a list raised
`TypeError`.

---

## Wave 20 — survey, and model2vec adopted · PR #16

The AI repo survey, and the one candidate that fixes the biggest gap in the store.

- `docs/SURVEY.md` — six candidates judged on licence, what they add, dependency
  weight and offline testability; a rejected list with reasons (GPL, frameworks,
  torch-heavy PDF stacks)
- `vrusha/store/embed.py` — `Model2VecEmbedder`: static embeddings, ~8 MB, numpy
  inference; dimension read **from the model**, vectors normalised, loaded
  lazily, falls back to `hash` with a printed reason
- `vrusha/config.py` — `store.embed_backend: model2vec`, `embed_model_static`

**Why:** the default embedder was `hash`, so the vector signal could never beat
BM25 — the largest quality gap in the project, visible in retrieval quality, in
the benchmark's isotropic row, and in the advice in `docs/ANN.md`.

**Tested:** dimension discovery, normalisation, the fallback and the aliases,
against a stub module — the hub is not reachable from CI, and a test that needs a
network fails for the wrong reason.

---

## Wave 19 — tools: dubforge, forge3d, cutforge · PR #15

One interface for the three engines, and an honest inventory.

- `vrusha/tools/__init__.py` — `ExternalTool`: found as `module` | `checkout` |
  `cli`, run as a **subprocess** with a whitelisted action list, JSON parsed when
  the tool emits it, timeouts enforced
- `vrusha/tools/{dubforge,forge3d,cutforge}.py` — three registrations
- `vrusha tools`, `vrusha tools NAME [--action] [--option k=v]`
- `docs/TOOLS.md`

**The decision:** the adapter is in-tree, the code is not. Copying dubforge's 83
files would buy drift and pull `trimesh`/`scipy`/`pillow` into a numpy-only
package; one clone, one command and one honest status line is what "merged" needs
to mean.

**What reading the repos found:** `cutforge` is a *specification* — its README
says so — and its LICENSE is "All rights reserved", which cannot be reconciled
with this repository's MIT. It is registered as `mode: specification` and never
available, so the listing tells the truth instead of promising an engine.

---

## Wave 18 — research loop · PR #14

A question in, an answer out, and every source that made it.

- `vrusha/research.py` — `search` → fetch → gate → `ingest` → `extract` → `ask`,
  returning sources as a first-class output
- a source is a URL, title, **licence**, retrieval time, chunk/table/formula
  counts, and `verified` (`unchanged` / `drifted` / `rewritten` / `gone`)
- `vrusha research "question" [--verify] [--licence MIT]`
- `docs/RESEARCH.md`, and this file

**Bugs:** `Answer.hits` is a count, not a list, so the citation loop threw
`TypeError`; a refused page returned zero sources with no explanation; and a
`harvest.min_words` override had **no effect at all** — the gate reads
`rules["quality.min_words"]`. A config key read by nothing is worse than no key.

---

## Wave 17 — math layer · PR #13

Formulae are canonicalised before matching, so two spellings of one expression
are one string.

- `vrusha/store/mathquery.py` — unicode → LaTeX (`∫₀¹`, `x²`, `α`), rendering
  commands dropped, brace-aware `\frac`/`\sqrt`, commutative ordering per side of
  `=`, outer parens stripped, symbols and subformulas, `match()` scoring
  exact > subformula > symbols
- `x_equations` beside the tables, written by `extract`, with document, url and licence
- `vrusha math "e^{i\pi}+1=0"`, `vrusha math` to list
- `docs/PROGRAM.md` (the six-part plan), `docs/MATH.md`

**Bugs:** `=` binds looser than `+`, so ordering the whole expression turned
`sin²+cos²=1` into `cos²=1+sin²`; `\frac` with a nested `\sqrt` did not parse and
left `frac` as a symbol matching everything; collapsing `\)+` ate a legitimate
closing paren; `\left(a+b\right)` canonicalised to `(a+b)`, not `a+b`.
`Costs $5 and $10` was read as two formulae.

---

## Wave 16 — tier-2 scripts · PR #12

Real Python against scraped rows, in a namespace, with the limits stated.

- `vrusha/store/sandbox.py` — user+network namespace (verified `ENETUNREACH`),
  `RLIMIT_CPU/AS/NPROC/FSIZE`, cleared environment, process group killed at the
  timeout, result validated (one row per input row, scalar cells, valid names)
- `x_columns.origin` = `script:<sha256 prefix>`, so a computed value is never
  mistaken for a stated one
- `vrusha derive --script PATH --allow-scripts [--timeout] [--isolation]`

**Not enforced, and documented as such:** filesystem read access, a determined
import escape, and any of it on a kernel without user namespaces.

---

## Fix — a date column is a measure, not a key · PR #11

`normalise()` folds separators, so `2026-11-27` reached the measure check as
`2026 11 27`, the ISO pattern stopped matching, and `launch = renewal` joined at
100% overlap. The pattern matches the folded form.

**Found by:** running `vrusha joins` by hand *after* the wave-14 merge. The tests
were green.

---

## Wave 14 — relation inference · PR #10

Which columns across tables are the same entity, stored with the evidence.

- `vrusha/store/relations.py` — key candidates (unique, non-null, short),
  Jaccard overlap across tables, edges in `x_joins` with `shared` and `overlap`
- `vrusha joins --build`, `vrusha joins`, `vrusha joins --table N`

**Bug:** the first run joined `price` to `price` and `uptime` to `uptime` at 100%
— three distinct prices in a three-row table pass a uniqueness test. A
mostly-numeric column is now excluded unless its name says identity.

---

## Wave 13 — harvest --extract · PR #9

The fetched page is read, not re-fetched.

- `Document.html` kept; `html_to_text(extractor=...)`: `simple` (default) |
  `trafilatura` | `auto`
- `records.extract_document()` — tables and JSON-LD from an in-memory page
- `vrusha harvest --extract [--mdy]`

**Decision reversed:** `auto` was the default for an hour; two existing network
tests failed because the stored text changed when trafilatura was installed. A
corpus must not change character because an optional package is present.

---

## Wave 12 — PDF tables · PR #8

Positioned text becomes a grid, or nothing. No PDF dependency on either side.

- `vrusha/store/pdf.py` — objects and `FlateDecode` via `zlib`, a content-stream
  tokeniser (`Tj TJ ' " Td TD Tm T* Tf`), rows from shared y **reversed** (a PDF's
  y axis points up), columns from recurring x, bands by vertical gap
- `.pdf` picked up by `extract`; the page text is stored for retrieval
- `examples/fixtures/tables/plans.pdf`, written by hand in the test helper

**Bugs:** every table came out upside down; a cell drawn as two runs more than
the column tolerance apart became two columns (now a stated limit).

---

## Wave 11 — JSON-LD · PR #7

Read the schema the page already publishes.

- `vrusha/store/jsonld.py` — grouped by `@type`, nested objects flattened
  (`offers.price` → `offers_price`), a single nested entity is a column not a
  table, several are a table, a broken block is skipped
- `x_tables.kind` (`jsonld` | `html-table`), added in place by a migration
- re-extraction is idempotent

**Bugs:** single nested entities produced one-row tables (`Brand`, `Offer`);
`extract` duplicated records on a second run; the single-file summary had a
different shape from the directory summary.

---

## Wave 10 — formulas · PR #6

Derived columns from a string that cannot execute anything.

- `vrusha/store/formula.py` — `ast`-walked whitelist: numbers, strings, columns,
  arithmetic, comparisons, `and/or/not`, `if/else`, and `min max round abs sum len
  if_null date_diff`. Attribute access, subscripts, comprehensions, lambdas and
  any other call are refused at compile time
- `vrusha derive --table N --name X --expr "..." [--guard ...]`, or `--spec`
- the whole spec compiles before any write

**Bug:** a function name is itself a `Name` node, so `round(price/3, 2)` was read
as a column called `round` and refused.

---

## Wave 9 — extraction · PR #4

Pages and CSVs become typed rows, and `verify --refetch`.

- `vrusha/store/extract.py` — HTML tables and CSV; header detection, type and
  unit inference; Devanagari/Arabic-Indic/Bengali digits, lakh grouping, scale
  words; `unit: mixed` rather than a sum that would be wrong
- `vrusha/store/records.py` — `x_tables` / `x_columns` / `x_rows`, rows as JSON,
  linked to document, chunk and licence
- `verify --refetch` — unchanged / drifted / rewritten / gone / licence-changed
  by word-shingle overlap, dry run unless `--apply`
- `vrusha extract --dir`, `vrusha tables`, `vrusha tables --id N`

**Bugs:** a single body row counted as "every row identical", rejecting every
two-row table; `%m/%d/%Y` sat in the day-first list.

---

## Wave 7 — benchmarks · PR #2

- `bench/suite.py` — recall@1/10/100 with distribution, p50/p95/p99, QPS, build
  time, index size, peak RSS, concurrency, pipeline stages
- `bench/report.py` → `docs/BENCHMARKS.md`, generated from JSON
- **The bug it found:** `is_stale()` called `vector_fingerprint()`, a `COUNT(*)`
  over 200k rows, **1,814 ms on every query**. Fixed with a revision counter in
  `meta`: native query latency 3,325 ms → 18.5 ms

---

## Wave 6 — dual-backend retrieval · PR #1

- `vrusha/store/ann.py` — segmented IVF over int8 or float32, exact rescore,
  atomic six-file format, staleness fingerprint
- `vrusha/store/backends.py`, `router.py` — exact | native | ragforge behind one
  `search()`; capability → resource → freshness → explore → speed → failover
- `vrusha/store/export.py`, `vrusha/serve.py` — SQLite → RagForge, and one JSON API
- `vrusha index build|stats|drop|export`, `vrusha backends`, `vrusha serve`,
  `vrusha query --explain`

**Bug:** the router only timed the backend that answered, so an unmeasured
backend could never win — it now probes it once.

---

## Waves 1–5 — before this file

`harvest` (search, fetch, robots, charset, gates), `address` (the numeric tree),
`passes` (merge, cluster, centroid, graph), `rules` (ten levels), `languages`
(20 profiles), `store` (SQLite + FTS5 + vectors), `tokenize`/`dataset`/`train`/
`generate` (BPE and TinyLM). The audit in `docs/audit/` records the defects found
in that period and their fixes.

---

## How to read a wave

Each wave is one PR, one squash commit on `main`, and one entry here. A wave that
finds a bug in an earlier wave gets its own entry (see the date fix), because the
fix is a change and the record should not quietly grow a correction.
