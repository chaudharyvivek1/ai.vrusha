# The documentation, indexed

**38 design documents, 129 work logs, 55 benchmark
reports, and a changelog.** This page is generated from the files themselves — run
`python tools/docs_index.py` after adding a document, and a test fails if it is stale.

## Start here

| document | what it answers |
|---|---|
| [PLAN-V3.md](PLAN-V3.md) | **the plan**: forty parts in nine phases, and what each one had to prove |
| [CHANGELOG.md](../CHANGELOG.md) | every wave in order, with the bug each one found |
| [work/README.md](work/README.md) | the part-by-part checklist: what is done, what is not |
| [benchmarks/README.md](benchmarks/README.md) | every measured number, and the report behind it |

## The three registers

| register | holds | count |
|---|---|---|
| `docs/*.md` | **design** — what a subsystem is and why | 38 |
| `docs/work/` | **evidence** — what a wave built, what broke, what is next | 129 |
| `docs/benchmarks/` | **numbers** — one report per subsystem, with method | 55 |

A design document without a work log is a plan nobody ran. A work log without a
benchmark is a claim nobody measured. The three are meant to be read together.

## Design documents

| document | what it answers |
|---|---|
| [ADDRESS.md](ADDRESS.md) | The address |
| [AGENTS.md](AGENTS.md) | The agent fabric: four levels, sixty-four workers, one blackboard |
| [ANN.md](ANN.md) | The vector index |
| [ANSWER-SELECTION.md](ANSWER-SELECTION.md) | Which sentence gets quoted, and why |
| [ARCHITECTURE-WEEK1.md](ARCHITECTURE-WEEK1.md) | The week — architecture for 168 unattended hours |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture |
| [AUDIT-2.md](AUDIT-2.md) | Second audit: the whole package, before the next plan |
| [BACKENDS.md](BACKENDS.md) | Two engines, one store |
| [BENCHMARK-CATALOGUE.md](BENCHMARK-CATALOGUE.md) | The benchmark landscape, and which of it this project can use |
| [BENCHMARK-LEDGER.md](BENCHMARK-LEDGER.md) | The benchmark ledger — every change, and what it did |
| [BENCHMARKS.md](BENCHMARKS.md) | Benchmarks |
| [BOARD.md](BOARD.md) | The blackboard |
| [BRAIN.md](BRAIN.md) | The brain: durable state for an agent that forgets every hour |
| [DECISION.md](DECISION.md) | The decision — what to do about the answer layer |
| [DRIVE-SYNC.md](DRIVE-SYNC.md) | The Drive folder — what it holds, and how to keep it current |
| [DRIVE.md](DRIVE.md) | The Drive contract — one folder, nine rooms, nothing that can drift |
| [EVALUATE.md](EVALUATE.md) | Evaluation: the numbers that make other claims checkable |
| [EXTRACT.md](EXTRACT.md) | From raw pages to related records |
| [LANES.md](LANES.md) | The lanes — nine schedules, three tiers, two pens |
| [MASTER-PLAN-V6.md](MASTER-PLAN-V6.md) | MASTER-PLAN-V6 — the ecosystem, built one hour at a time |
| [MASTER-PLAN.md](MASTER-PLAN.md) | Master plan: where this project goes next |
| [MASTER-PROMPT.md](MASTER-PROMPT.md) | The master prompt — one hour, one task, nothing lost |
| [MATH.md](MATH.md) | Formulae, as formulae |
| [MODEL.md](MODEL.md) | The model |
| [OPERATIONS.md](OPERATIONS.md) | Operations |
| [PASSES.md](PASSES.md) | The passes |
| [PLAN-V3.md](PLAN-V3.md) | Plan V3: the review, the repo, and a deeper plan than either |
| [PLAN-V4.md](PLAN-V4.md) | Plan V4 — from "we built it" to "we can prove it" |
| [PLAN-V5.md](PLAN-V5.md) | PLAN-V5 — the state, and what comes next |
| [PLAN-V7.md](PLAN-V7.md) | PLAN-V7 — the evidence reorders the work |
| [PROGRAM.md](PROGRAM.md) | The program, in parts |
| [RESEARCH.md](RESEARCH.md) | Research: a question, an answer, and every source that made it |
| [REVIEW-SCHEDULE.md](REVIEW-SCHEDULE.md) | The review schedule — file by file, in order |
| [RULES.md](RULES.md) | The ten levels |
| [SCOPE.md](SCOPE.md) | Scope — what this can win at, and what it cannot |
| [SERVE.md](SERVE.md) | The JSON API |
| [SURVEY.md](SURVEY.md) | The AI repo survey |
| [TOOLS.md](TOOLS.md) | Tools: dubforge, forge3d, cutforge |

## Benchmark reports

Every number in this repository has a report behind it, and every report says what it
does **not** measure.

| report | subject |
|---|---|
| [01-blackboard.md](benchmarks/01-blackboard.md) | The blackboard |
| [02-claims.md](benchmarks/02-claims.md) | Claims and leases |
| [03-registry.md](benchmarks/03-registry.md) | The 64-slot registry |
| [04-address.md](benchmarks/04-address.md) | The address ranking |
| [05-rerank.md](benchmarks/05-rerank.md) | The reranker |
| [06-retrieval.md](benchmarks/06-retrieval.md) | Retrieval, end to end |
| [07-ingest.md](benchmarks/07-ingest.md) | Ingestion |
| [08-extract.md](benchmarks/08-extract.md) | Extraction |
| [09-serve.md](benchmarks/09-serve.md) | The JSON API |
| [10-index_delta.md](benchmarks/10-index_delta.md) | Delta indexing |
| [11-snapshot.md](benchmarks/11-snapshot.md) | Snapshots |
| [12-entities.md](benchmarks/12-entities.md) | Entities from prose |
| [13-edges.md](benchmarks/13-edges.md) | Relations with evidence |
| [14-communities.md](benchmarks/14-communities.md) | Communities |
| [15-paths.md](benchmarks/15-paths.md) | Multi-hop paths |
| [16-graphboost.md](benchmarks/16-graphboost.md) | The bounded graph boost |
| [17-compaction.md](benchmarks/17-compaction.md) | Compaction |
| [18-anticipate.md](benchmarks/18-anticipate.md) | Anticipation |
| [19-orchestrator.md](benchmarks/19-orchestrator.md) | The orchestration loop |
| [20-pool.md](benchmarks/20-pool.md) | The worker pool |
| [21-remote.md](benchmarks/21-remote.md) | Remote agents |
| [22-remote-loop.md](benchmarks/22-remote-loop.md) | The loop over HTTP |
| [23-compare.md](benchmarks/23-compare.md) | Four levels against one agent |
| [24-render.md](benchmarks/24-render.md) | Shell detection |
| [25-ocr.md](benchmarks/25-ocr.md) | Identifying an image |
| [26-beir.md](benchmarks/26-beir.md) | BEIR sets |
| [27-safety.md](benchmarks/27-safety.md) | Scanning for instructions |
| [28-fuzz.md](benchmarks/28-fuzz.md) | Fuzzing the parsers |
| [29-graph-real.md](benchmarks/29-graph-real.md) | The graph on a real corpus |
| [30-multistep.md](benchmarks/30-multistep.md) | A multi-step goal |
| [31-evidence.md](benchmarks/31-evidence.md) | Merging findings |
| [32-retrieval-rerun.md](benchmarks/32-retrieval-rerun.md) | Retrieval, re-run on one machine |
| [33-docx.md](benchmarks/33-docx.md) | Reading and writing a .docx |
| [34-xlsx.md](benchmarks/34-xlsx.md) | Reading and writing a .xlsx |
| [35-pptx.md](benchmarks/35-pptx.md) | Building a deck |
| [36-pdf.md](benchmarks/36-pdf.md) | Writing a PDF |
| [37-pdf-form.md](benchmarks/37-pdf-form.md) | A fillable PDF form |
| [38-scan.md](benchmarks/38-scan.md) | Finding scanned pages |
| [39-formula.md](benchmarks/39-formula.md) | Parsing formulas |
| [40-redact.md](benchmarks/40-redact.md) | Redaction |
| [41-media.md](benchmarks/41-media.md) | Storing images as chunks |
| [42-beir-scifact.md](benchmarks/42-beir-scifact.md) | scifact, a real BEIR set |
| [43-embedders.md](benchmarks/43-embedders.md) | Two embedders, side by side |
| [44-docvqa.md](benchmarks/44-docvqa.md) | A fact inside a generated document |
| [45-safety-eval.md](benchmarks/45-safety-eval.md) | The safety scanner, measured |
| [46-heldout.md](benchmarks/46-heldout.md) | Held-out attacks |
| [47-planted.md](benchmarks/47-planted.md) | Planted facts through compaction |
| [48-names.md](benchmarks/48-names.md) | Who the extractor finds, by name shape |
| [49-baseline.md](benchmarks/49-baseline.md) | Vector retrieval against SQLite FTS5 + BM25 |
| [51-news-corpus.md](benchmarks/51-news-corpus.md) | A third genre: news |
| [52-answers.md](benchmarks/52-answers.md) | What `ask` says |
| [53-answer-facts.md](benchmarks/53-answer-facts.md) | The answer, against a fact it must contain |
| [54-identifier-set.md](benchmarks/54-identifier-set.md) | A 400-item set, and the first significant result |
| [55-prose-facts.md](benchmarks/55-prose-facts.md) | The prose signal, and why it cannot rank |
| [56-density.md](benchmarks/56-density.md) | Signal density, measured before building |

## Work logs — the numbered parts

One per part of `PLAN-V3.md`: what was built, what was measured, what broke, what is next.

| log | subject |
|---|---|
| [part-01-metrics.md](work/part-01-metrics.md) | Part 1 — the metrics |
| [part-02-eval-set.md](work/part-02-eval-set.md) | Part 2 (and 3) — the 40-question set, and the loader that refuses a bad one |
| [part-04-cost.md](work/part-04-cost.md) | Part 4 — cost accounting |
| [part-06-docx.md](work/part-06-docx.md) | Part 6 — `.docx` read and write |
| [part-07-xlsx.md](work/part-07-xlsx.md) | Part 7 — `.xlsx` read and write |
| [part-08-pptx.md](work/part-08-pptx.md) | Part 8 — `.pptx` build |
| [part-09-pdf.md](work/part-09-pdf.md) | Part 9 — PDF generation |
| [part-10-pdf-form.md](work/part-10-pdf-form.md) | Part 10 — PDF form fill |
| [part-11-ocr.md](work/part-11-ocr.md) | Part 11 — OCR on a scanned page |
| [part-12-formula.md](work/part-12-formula.md) | Part 12 — spreadsheet formulas as data |
| [part-13-redact.md](work/part-13-redact.md) | Part 13 — redaction, and Phase 1 closed |
| [part-14-rerank-seam.md](work/part-14-rerank-seam.md) | Part 14 — the reranker seam |
| [part-15-lexical-rerank.md](work/part-15-lexical-rerank.md) | Part 15 (and 17) — the lexical reranker, and the decision |
| [part-16-cross-encoder.md](work/part-16-cross-encoder.md) | Part 16 — the optional cross-encoder, and the honest verdict |
| [part-18-delta-index.md](work/part-18-delta-index.md) | Part 18 — delta segments: an append must not rewrite the index |
| [part-19-upsert-delete.md](work/part-19-upsert-delete.md) | Part 19 — upsert and delete: the newest mention wins |
| [part-20-compaction.md](work/part-20-compaction.md) | Part 20 — compaction, and a lock that can be broken |
| [part-21-snapshots.md](work/part-21-snapshots.md) | Part 21 — versioned snapshots, and Phase 3 closed |
| [part-22-prose-entities.md](work/part-22-prose-entities.md) | Part 22 — entities from prose |
| [part-23-relations.md](work/part-23-relations.md) | Part 23 — relations with evidence |
| [part-24-communities.md](work/part-24-communities.md) | Part 24 — communities by label propagation |
| [part-25-paths.md](work/part-25-paths.md) | Part 25 — multi-hop paths |
| [part-26-graphboost.md](work/part-26-graphboost.md) | Part 26 — bounded graph ranking, and Phase 4 closed |
| [part-27-compaction.md](work/part-27-compaction.md) | Parts 27–28 — compaction, and a summary you can check |
| [part-29-offload.md](work/part-29-offload.md) | Part 29 — offload |
| [part-30-anticipate.md](work/part-30-anticipate.md) | Part 30 — anticipation, and Phase 5 closed |
| [part-31-orchestrator.md](work/part-31-orchestrator.md) | Part 31 — the orchestration loop |
| [part-32-pool.md](work/part-32-pool.md) | Part 32 — the bounded worker pool |
| [part-33-remote.md](work/part-33-remote.md) | Part 33 — remote agents, and the bug that stopped it |
| [part-33-run-view.md](work/part-33-run-view.md) | Part 33 — `GET /run/<id>`, the tree and the critical path |
| [part-34-remote-loop.md](work/part-34-remote-loop.md) | Part 34 — the loop over HTTP |
| [part-35-compare.md](work/part-35-compare.md) | Part 35 — four levels against one agent, and Phase 6 closed |
| [part-36-render.md](work/part-36-render.md) | Part 36 — JavaScript-rendered pages |
| [part-37-media.md](work/part-37-media.md) | Part 37 — an image as a chunk with a caption and a source |
| [part-37-ocr.md](work/part-37-ocr.md) | Part 37 — images: metadata measured, text a seam |
| [part-38-beir.md](work/part-38-beir.md) | Part 38 — external datasets, and Phase 7 closed |
| [part-39-closed.md](work/part-39-closed.md) | Part 39, closed — 10,000 mutated inputs |
| [part-39-safety.md](work/part-39-safety.md) | Part 39 — the injection surface |
| [part-40-fuzz.md](work/part-40-fuzz.md) | Part 40 — fuzzing, and the programme closed |

## Work logs — everything else

Corpus work, refactors, comparisons and tests that were not a numbered part.

| log | subject |
|---|---|
| [ampersand-segmentation.md](work/ampersand-segmentation.md) | `&` segmentation — a name, or two companies |
| [bug-hunt-wave122.md](work/bug-hunt-wave122.md) | The bug hunt — 426 lint findings, and the one that mattered |
| [ci-extras.md](work/ci-extras.md) | Two CI workflows, and why the pair is the check |
| [conflict-detection.md](work/conflict-detection.md) | Conflict detection — reporting, not resolving |
| [ddg-blocked.md](work/ddg-blocked.md) | "No results" and "blocked" are different failures |
| [docs-index.md](work/docs-index.md) | The documentation index, generated |
| [evidence-aggregator.md](work/evidence-aggregator.md) | A cross-stage evidence aggregator |
| [formula-sheet-qualifier.md](work/formula-sheet-qualifier.md) | The sheet qualifier on a range |
| [formula-structured.md](work/formula-structured.md) | Structured table references |
| [gap-1-not-a-gap.md](work/gap-1-not-a-gap.md) | Gap 1 was not a gap |
| [hybrid-measured.md](work/hybrid-measured.md) | The hybrid, measured — and it does not pay |
| [ingest-floor.md](work/ingest-floor.md) | The 120-word floor — harvest keeps it, an explicit ingest does not |
| [languages-and-drive-export.md](work/languages-and-drive-export.md) | Seven more languages, a user profile directory, and the Drive export |
| [multistep-second-corpus.md](work/multistep-second-corpus.md) | Does the orchestration win generalise? |
| [name-fix-ampersand.md](work/name-fix-ampersand.md) | The `&` fix — 0.763 → 0.895 exact |
| [new-profiles-validated.md](work/new-profiles-validated.md) | The seven new profiles, validated against a sentence each |
| [option-1-real-corpus.md](work/option-1-real-corpus.md) | Option 1 — a corpus that is not documentation |
| [option-1b-resolution-wired.md](work/option-1b-resolution-wired.md) | Option 1b — resolution wired into the graph |
| [option-1c-bare-suffix.md](work/option-1c-bare-suffix.md) | Option 1c — a bare corporate suffix is not a name |
| [option-2-graph-boost.md](work/option-2-graph-boost.md) | Option 2 — the graph boost, on a corpus that has a graph |
| [option-2b-denser-graph.md](work/option-2b-denser-graph.md) | Option 2b — a denser graph, and the boost still does nothing |
| [option-3-multistep.md](work/option-3-multistep.md) | Option 3 — a multi-step goal, and the bug it uncovered |
| [option-3b-dependency-graph.md](work/option-3b-dependency-graph.md) | Option 3b — the second shape: a dependency graph |
| [option-3c-graph-on-real-goal.md](work/option-3c-graph-on-real-goal.md) | Option 3c — the graph on the real goal |
| [optional-deps-check.md](work/optional-deps-check.md) | A static check for optional dependencies |
| [pptx-foreign-writer.md](work/pptx-foreign-writer.md) | The `.pptx` reader against a foreign writer |
| [pptx-reader.md](work/pptx-reader.md) | A `.pptx` reader — the writer shipped without one |
| [readme-refresh.md](work/readme-refresh.md) | The README, refreshed — and guarded |
| [refactor-one-loop.md](work/refactor-one-loop.md) | Refactor — one loop instead of two |
| [remote-folded.md](work/remote-folded.md) | `run_remote` folded into the shared loop |
| [remote-registry-test.md](work/remote-registry-test.md) | A test for the deliberate no-op |
| [rerank-measured.md](work/rerank-measured.md) | The rerankers, measured against no reranker |
| [second-corpus-arxiv.md](work/second-corpus-arxiv.md) | A corpus that is not Wikipedia |
| [stage2-pairs.md](work/stage2-pairs.md) | Stage 2 — the training pairs, and the ceiling that decides whether they are worth it |
| [stage3-trained-reranker.md](work/stage3-trained-reranker.md) | Stage 3 — a trained reranker, and the weights that explain the null |
| [stage3b-leakage.md](work/stage3b-leakage.md) | Stage 3b — the leakage I nearly shipped, and the feature that beat the model |
| [stage4-gates.md](work/stage4-gates.md) | Stage 4 — the five gates, and the candidate they reject |
| [stage5-tiebreak.md](work/stage5-tiebreak.md) | Stage 5 — the tiebreak, and the conclusion it forces |
| [stage6-confidence.md](work/stage6-confidence.md) | Stage 6 — where the errors live, and why gating cannot find them |
| [technical-predicates.md](work/technical-predicates.md) | A predicate set for technical prose |
| [third-corpus-news.md](work/third-corpus-news.md) | A third corpus: news, and the limit it found |
| [tokenizer-stage1.md](work/tokenizer-stage1.md) | Stage 1 — the tokenizer, and the silent fallback that blocked it |
| [v3-audit.md](work/v3-audit.md) | V3, audited before V4 starts |
| [v4-part-41-beir.md](work/v4-part-41-beir.md) | V4 Part 41 — BEIR on a real dataset |
| [v4-part-42-embedders.md](work/v4-part-42-embedders.md) | V4 Part 42 — the embedder comparison |
| [v4-part-43-docvqa.md](work/v4-part-43-docvqa.md) | V4 Part 43 — DocVQA-shaped: a fact inside a document this project wrote |
| [v4-part-44-safety-eval.md](work/v4-part-44-safety-eval.md) | V4 Part 44 — the safety scanner, measured |
| [v4-part-44b-mention.md](work/v4-part-44b-mention.md) | Widening the mention rule — 0.20 → 0.00 false positives |
| [v4-part-44c-misses.md](work/v4-part-44c-misses.md) | The eight misses — 0.60 → 1.00 recall |
| [v4-part-45-heldout.md](work/v4-part-45-heldout.md) | V4 Part 45 — held-out attacks, and the number that reframes wave 103 |
| [v4-part-45b-normalise.md](work/v4-part-45b-normalise.md) | Normalising before matching — encoding 1/4 → 4/4 |
| [v4-part-46-planted.md](work/v4-part-46-planted.md) | V4 Part 46 — planted facts, and a verifier that earns its name |
| [v4-part-47-bias.md](work/v4-part-47-bias.md) | V4 Part 47 — who the extractor finds, by name shape |
| [v4-part-48-baseline.md](work/v4-part-48-baseline.md) | V4 Part 48 — the baseline table, and V4 closed |
| [v4-part-49-answers.md](work/v4-part-49-answers.md) | V4 Part 49 — what `ask` says, measured for the first time |
| [v4-part-50-selection.md](work/v4-part-50-selection.md) | V4 Part 50 — where the answer is lost |
| [v4-part-51-semantic.md](work/v4-part-51-semantic.md) | V4 Part 51 — semantic selection, measured, and it does not help |
| [v4-part-52-window.md](work/v4-part-52-window.md) | V4 Part 52 — the unit, not the scorer |
| [v4-part-53-noise.md](work/v4-part-53-noise.md) | V4 Part 53 — the benchmark could not see the differences it was measuring |
| [v4-part-54-paired.md](work/v4-part-54-paired.md) | V4 Part 54 — the paired test, and what it settles |
| [v4-part-55-facts.md](work/v4-part-55-facts.md) | V4 Part 55 — a checkable answer set, and the 9 items that were wrong |
| [v4-part-56-identifier.md](work/v4-part-56-identifier.md) | V4 Part 56 — preferring the identifier, and what one question is worth |
| [v4-part-57-bigger-set.md](work/v4-part-57-bigger-set.md) | V4 Part 57 — a 400-item set, and the first default earned by evidence |
| [v4-part-58-scope.md](work/v4-part-58-scope.md) | V4 Part 58 — the scope of the identifier bonus, measured |
| [v4-part-59-prose-signal.md](work/v4-part-59-prose-signal.md) | V4 Part 59 — the prose signal, and why a bonus that fires on everything ranks nothing |
| [v4-part-60-density.md](work/v4-part-60-density.md) | V4 Part 60 — measure the density before building the signal |
| [v4-part-61-falsified.md](work/v4-part-61-falsified.md) | V4 Part 61 — the prediction failed, and that is the result |
| [v4-part-62-settled.md](work/v4-part-62-settled.md) | V4 Part 62 — the 2,000-item set, and the falsification that was itself wrong |
| [v4-part-63-band-signal-can-hurt.md](work/v4-part-63-band-signal-can-hurt.md) | V4 Part 63 — a signal in the density band that makes things worse |
| [v4-part-65-quantity.md](work/v4-part-65-quantity.md) | V4 Part 65 — a question-dependent signal: two conditions solved, one still fails |
| [v4-part-66-shape.md](work/v4-part-66-shape.md) | V4 Part 66 — two structural hypotheses, both wrong |
| [v4-part-67-cross-encoder.md](work/v4-part-67-cross-encoder.md) | V4 Part 67 — the cross-encoder, and why the proxies were better |
| [v4-part-68-union.md](work/v4-part-68-union.md) | V4 Part 68 — the union hybrid, and the rule that covers both hybrids |
| [v4-part-69-intervals.md](work/v4-part-69-intervals.md) | V4 Part 69 — no rate leaves the registry without its interval |
| [v4-part-70-precise-headline.md](work/v4-part-70-precise-headline.md) | V4 Part 70 — the headline is the most precise number, not the highest |
| [v4-part-71-more-items.md](work/v4-part-71-more-items.md) | V4 Part 71 — doubling the fact set, and the number that moved down |
| [v4-part-72-bias-check.md](work/v4-part-72-bias-check.md) | V4 Part 72 — did the new facts inflate the bonus? |
| [v4-part-73-defaults-verified.md](work/v4-part-73-defaults-verified.md) | V4 Part 73 — every default, verified on the fact set |
| [wave156-training-folder.md](work/wave156-training-folder.md) | Wave 156 — the training folder |
| [wave164-training-record.md](work/wave164-training-record.md) | Wave 164 — the training record, on one page |
| [wave165-synthesis-updated.md](work/wave165-synthesis-updated.md) | Wave 165 — the synthesis now reflects the arc that tested it |
| [wave167-seam-audit.md](work/wave167-seam-audit.md) | Wave 167 — re-testing the five blocked seams, and one wall moved |
| [wave169-part79.md](work/wave169-part79.md) | Part 79 — the fact set grows to 45, and a guard that counted decimals as identifiers |
| [wave170-part79b.md](work/wave170-part79b.md) | Part 79 (cont.) — 57 items, and the number that keeps falling |
| [wave171-convergence.md](work/wave171-convergence.md) | Part 79 (cont.) — 69 items, and the number stops falling |
| [wave173-part79-done.md](work/wave173-part79-done.md) | Part 79 complete — 86 items, ±0.10, and the convergence that was not one |
| [wave174-part80.md](work/wave174-part80.md) | Part 80 — 110 items, and the falls are a corpus effect |
| [wave175-per-document.md](work/wave175-per-document.md) | Per document — the spread is in retrieval, and it is enormous |
| [wave176-two-failure-modes.md](work/wave176-two-failure-modes.md) | Per document — two failure modes, and they live in different documents |
| [work-register-generated.md](work/work-register-generated.md) | The work register: status by hand, list generated |
