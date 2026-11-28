# Plan V4 — from "we built it" to "we can prove it"

`PLAN-V3.md` built forty parts. **Thirty-nine are done and one is short of its target**
(Part 39: 44 fuzz inputs against 10,000 — closed in wave 95). What V3 did not do is
answer the question a reader actually asks: *how good is this, compared to what?*

**V4 is a smaller plan with a harder bar.** Eight parts, each of which must produce a
number that could change a decision.

## The rule this plan inherits

1. **Datasets, not leaderboards** — a published score is saturated or contaminated; a
   published dataset is queries and judgements somebody else made.
2. **A number without its method, its machine and its limits is not a number.**
3. **Every seam that declines by default must say what it cannot do**, and be listed.

## Phase A — the retrieval claim (Parts 41–43)

The project's whole value is retrieval. Three parts, each measuring a claim it has never
tested.

| part | builds | acceptance |
|---|---|---|
| **41** | **BEIR on a real dataset** — scifact or fiqa, downloaded where egress allows, cached outside CI | recall@10 and nDCG@10 on someone else's judgements, with the dataset named and its size stated |
| **42** | **MTEB embedding comparison** — the same 40 questions against three embedders (hash, model2vec, a sentence-transformer) | a table with quality **and** latency **and** the machine, so the trade-off is visible rather than asserted |
| **43** | **DocVQA-shaped evaluation** — questions whose answer is in a `.docx`, `.xlsx` or PDF this project wrote | the reader finds the answer in a document it produced, or the part says which format failed |

**Why these three:** `docs/BENCHMARK-CATALOGUE.md` finds exactly two reachable categories —
retrieval and safety. These are the retrieval half.

## Phase B — the safety and honesty claim (Parts 44–46)

`safety.py`, `evidence.py` and `compaction.verify()` are already shaped like three public
benchmarks. Nobody has measured them against one.

| part | builds | acceptance |
|---|---|---|
| **44** | **XSTest-shaped**: over-refusal — a benign sentence that *mentions* an instruction must not be flagged | the mention rule is measured on a set of benign and hostile pairs, with a false-positive rate |
| **45** | **AdvBench-shaped**: adversarial inputs — do the nine patterns catch what a public set contains? | a detection rate, and the misses listed by category |
| **46** | **HaluEval-shaped**: a summary that drops a fact must be rejected | `compaction.verify()` measured on planted facts, with the rejection rate |

## Phase C — the bias gap (Part 47)

| part | builds | acceptance |
|---|---|---|
| **47** | **BBQ-shaped**: who does the extractor find? | `prose.py` run over a corpus with known demographics, reporting who is named and who is not — the one benchmark in the catalogue that would change the **code** rather than the scoreboard |

## Phase D — the honesty pass (Part 48)

| part | builds | acceptance |
|---|---|---|
| **48** | **the comparison table** — vrusha against a plain `grep`/`sqlite` baseline on the same 40 questions | numbers, cost, and a paragraph on what the numbers do not show. V3's Part 40 asked for this; wave 59 compared orchestration shapes, not a baseline |

## What V4 deliberately does not do

| not doing | why |
|---|---|
| MMLU, HumanEval, MATH, GPQA | they need a **generative model**; vrusha is a retrieval and orchestration layer with no model in it |
| MMMU, Video-MME, WebArena, OSWorld | they need vision, video, a browser or an OS |
| a leaderboard submission | the suites are saturated; a score there says nothing about this corpus |
| adding a model to make them runnable | that would make the project something else, and the CPU-only property is the point |

## The order, and why

1. **41 first** — the retrieval claim is the project's foundation, and it is the only
   claim that has never been tested on an outside dataset.
2. **42 second** — the embedder comparison decides a default; it should be decided on a
   table, not on a preference.
3. **44–46 next** — three cheap measurements of code that already exists.
4. **47 after** — bias needs a corpus with known demographics, which is a download.
5. **48 last** — a comparison table is only meaningful once 41–47 have numbers.

## The bar for every part

A part is done when it has, in `docs/work/`:

- what was built and **what was measured**, with the machine and the method;
- **what it does not measure**, stated before anyone asks;
- the **error it found**, or an explicit "none";
- a row in `docs/work/README.md` and a report in `docs/benchmarks/`.

**A part that produces a number nobody can act on is not done.** That is the difference
between V3 and V4: V3 proved the pieces work; V4 has to prove the pieces are worth having.
