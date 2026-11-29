# The work log

Every part of `docs/PLAN-V3.md` gets a file here when it is finished, and this
page is the checklist. A part is only "done" when its file exists and says what
broke.

**Why this exists:** `CHANGELOG.md` records what shipped. This records what
*happened* — what was pending, what was broken, how it was found, and what the
next goal is. Those are different questions, and the second one is the one asked
at the start of the next part.

## The checklist

Status: `[x]` done · `[~]` partly · `[ ]` not started · `[-]` deliberately skipped

### Phase 0 — measurement

| # | part | status | file |
|---|---|---|---|
| 1 | metrics: recall, precision, MRR, nDCG, citation, faithfulness | `[x]` | [part-01](part-01-metrics.md) |
| 2 | the 40-question evaluation set, with passage labels | `[x]` | [part-02](part-02-eval-set.md) |
| 3 | `vrusha evaluate --set` — one command, one table | `[x]` | [part-02](part-02-eval-set.md) |
| 4 | cost accounting per answered question | `[x]` | [part-04](part-04-cost.md) |
| 5 | BEIR / CRAG subset loader (optional, cached, never in CI) | `[x]` | [part-38](part-38-beir.md) — loader tested; **real download blocked here** |

### Phase 1 — documents

| # | part | status |
|---|---|---|
| 6 | `.docx` read and write | `[x]` | [part-06](part-06-docx.md) — round-trips; **no dependency** |
| 7 | `.xlsx` read and write | `[x]` | [part-07](part-07-xlsx.md) — types intact; **formula never evaluated** |
| 8 | `.pptx` build | `[x]` | [part-08](part-08-pptx.md) — opens; **2 bugs only a converter could find** |
| 9 | PDF generation | `[x]` | [part-09](part-09-pdf.md) — 2.41 ms/10 pages; **no library** |
| 10 | PDF form fill | `[x]` | [part-10](part-10-pdf-form.md) — readable **and visible** |
| 11 | OCR (optional extra) | `[x]` | [part-11](part-11-ocr.md) — detection free; **hint tested**, tesseract absent |
| 12 | spreadsheet formulas as data | `[x]` | [part-12](part-12-formula.md) — 24 µs each; **never evaluated** |
| 13 | redaction | `[x]` | [part-13](part-13-redact.md) — 22.4 ms; **leaked_in_pdf=0** |

### Phase 2 — reranking

| # | part | status |
|---|---|---|
| 14 | the reranker seam | `[x]` | [part-14](part-14-rerank-seam.md) |
| 15 | a lexical reranker (no model) | `[x]` | [part-15](part-15-lexical-rerank.md) |
| 16 | an optional cross-encoder (ONNX) | `[x]` | [part-16](part-16-cross-encoder.md) — built, **not adopted**: 755 MB/batch
| 17 | the honest comparison, and the decision | `[x]` | [part-15](part-15-lexical-rerank.md), [part-16](part-16-cross-encoder.md) — lexical opt-in, cross-encoder not adopted |

### Phase 3 — incremental indexing

| # | part | status |
|---|---|---|
| 18 | delta segments | `[x]` | [part-18](part-18-delta-index.md) — **24× faster than a rebuild** |
| 19 | upsert and delete | `[x]` | [part-19](part-19-upsert-delete.md) |
| 20 | background compaction | `[x]` | [part-20](part-20-compaction.md) |
| 21 | versioned snapshots | `[x]` | [part-21](part-21-snapshots.md) |

### Phase 4 — graph

| # | part | status |
|---|---|---|
| 22 | entity extraction from prose | `[x]` | [part-22](part-22-prose-entities.md) |
| 23 | relation extraction with evidence | `[x]` | [part-23](part-23-relations.md) |
| 24 | community detection | `[x]` | [part-24](part-24-communities.md) |
| 25 | multi-hop expansion | `[x]` | [part-25](part-25-paths.md) |
| 26 | bounded graph ranking | `[x]` | [part-26](part-26-graphboost.md) — **off**: nothing to boost |

### Phase 5 — compaction and anticipation

| # | part | status | work log |
|---|---|---|---|
| 27 | compaction at 85% of a budget | `[x]` | [part-27](part-27-compaction.md) — 23% of the tokens, verified |
| 28 | verifiable summaries carrying their `seq` range | `[x]` | [part-27](part-27-compaction.md) — `verify()` rejects a dropped decision |
| 29 | offload past 20,000 tokens, leaving a reference | `[x]` | [part-29](part-29-offload.md) — 3.7 ms, ratio 0.0 |
| 30 | anticipation: prefetch the next context | `[x]` | [part-30](part-30-anticipate.md) — hit 0.8 µs; 3 tasks, 500 ms |

### Phase 6 — orchestration

| # | part | status | work log |
|---|---|---|---|
| 31 | L1 → L2 → L3 over board + claims + registry | `[x]` | [part-31](part-31-orchestrator.md) — 7 ms/task |
| 32 | remote agents over the same protocol | `[x]` | [part-33](part-33-remote.md) — 6.5 ms round trip |
| 33 | `GET /run/<id>`: the tree, states, critical path | `[x]` | [part-33-run](part-33-run-view.md) — **built late, see the note below** |
| 34 | the caps, enforced at spawn | `[x]` | registry capacity + refusal reason (wave 40) |

### Phase 7 — the gaps the review found

| # | part | status | work log |
|---|---|---|---|
| 35 | JS-rendered pages, behind a seam | `[x]` | [part-36](part-36-render.md) — detection 26 µs; browser **unmeasured** |
| 36 | image text (OCR in the fetch path) | `[x]` | [part-37](part-37-ocr.md), [part-11](part-11-ocr.md) — hint tested, tesseract absent |
| 37 | multimodal metadata: an image as a chunk with a caption | `[x]` | [part-37](part-37-media.md) — 663 µs per image |

### Phase 8 — hardening and honesty

| # | part | status | work log |
|---|---|---|---|
| 38 | injection detection across every ingest path | `[x]` | [part-39](part-39-safety.md) — 42× faster after the gate |
| 39 | fuzzing HTML / PDF / CSV / JSON-LD | `[x]` | [part-40](part-40-fuzz.md), [closed](part-39-closed.md) — **10,000 inputs, 0 exceptions** |
| 40 | the honest comparison table | `[x]` | [part-35](part-35-compare.md) — quality identical, 42 entries |

## Where the register and the plan diverged

This table was written from an **earlier draft** of `PLAN-V3.md` and never reconciled
with the plan that was executed. Waves 52–92 did the work under different numbers, so
for a while this page marked completed parts `[ ]` and carried rows for parts nobody
built. Corrected in wave 93.

| plan part | what the plan asked | what exists |
|---|---|---|
| **33** | `GET /run/<id>`, critical path | **built in wave 93** |
| **37** | image as a chunk with a caption | **built in wave 94** |
| **39** | 10,000 mutated inputs | **closed in wave 95** — 10,000 inputs, 0 unhandled exceptions |

**All forty parts are now done.** Part 39 was short of its own target until wave 95, which
is why this page states the target rather than only the tick.

---

<!-- generated: work logs, do not edit below -->
**129 work logs.** The status above is hand-written; this list is
generated by `python tools/docs_index.py`, so a new log cannot go missing.

### The numbered parts (39)

| log | what it covers |
|---|---|
| [part-01-metrics.md](part-01-metrics.md) | Part 1 — the metrics |
| [part-02-eval-set.md](part-02-eval-set.md) | Part 2 (and 3) — the 40-question set, and the loader that refuses a bad one |
| [part-04-cost.md](part-04-cost.md) | Part 4 — cost accounting |
| [part-06-docx.md](part-06-docx.md) | Part 6 — `.docx` read and write |
| [part-07-xlsx.md](part-07-xlsx.md) | Part 7 — `.xlsx` read and write |
| [part-08-pptx.md](part-08-pptx.md) | Part 8 — `.pptx` build |
| [part-09-pdf.md](part-09-pdf.md) | Part 9 — PDF generation |
| [part-10-pdf-form.md](part-10-pdf-form.md) | Part 10 — PDF form fill |
| [part-11-ocr.md](part-11-ocr.md) | Part 11 — OCR on a scanned page |
| [part-12-formula.md](part-12-formula.md) | Part 12 — spreadsheet formulas as data |
| [part-13-redact.md](part-13-redact.md) | Part 13 — redaction, and Phase 1 closed |
| [part-14-rerank-seam.md](part-14-rerank-seam.md) | Part 14 — the reranker seam |
| [part-15-lexical-rerank.md](part-15-lexical-rerank.md) | Part 15 (and 17) — the lexical reranker, and the decision |
| [part-16-cross-encoder.md](part-16-cross-encoder.md) | Part 16 — the optional cross-encoder, and the honest verdict |
| [part-18-delta-index.md](part-18-delta-index.md) | Part 18 — delta segments: an append must not rewrite the index |
| [part-19-upsert-delete.md](part-19-upsert-delete.md) | Part 19 — upsert and delete: the newest mention wins |
| [part-20-compaction.md](part-20-compaction.md) | Part 20 — compaction, and a lock that can be broken |
| [part-21-snapshots.md](part-21-snapshots.md) | Part 21 — versioned snapshots, and Phase 3 closed |
| [part-22-prose-entities.md](part-22-prose-entities.md) | Part 22 — entities from prose |
| [part-23-relations.md](part-23-relations.md) | Part 23 — relations with evidence |
| [part-24-communities.md](part-24-communities.md) | Part 24 — communities by label propagation |
| [part-25-paths.md](part-25-paths.md) | Part 25 — multi-hop paths |
| [part-26-graphboost.md](part-26-graphboost.md) | Part 26 — bounded graph ranking, and Phase 4 closed |
| [part-27-compaction.md](part-27-compaction.md) | Parts 27–28 — compaction, and a summary you can check |
| [part-29-offload.md](part-29-offload.md) | Part 29 — offload |
| [part-30-anticipate.md](part-30-anticipate.md) | Part 30 — anticipation, and Phase 5 closed |
| [part-31-orchestrator.md](part-31-orchestrator.md) | Part 31 — the orchestration loop |
| [part-32-pool.md](part-32-pool.md) | Part 32 — the bounded worker pool |
| [part-33-remote.md](part-33-remote.md) | Part 33 — remote agents, and the bug that stopped it |
| [part-33-run-view.md](part-33-run-view.md) | Part 33 — `GET /run/<id>`, the tree and the critical path |
| [part-34-remote-loop.md](part-34-remote-loop.md) | Part 34 — the loop over HTTP |
| [part-35-compare.md](part-35-compare.md) | Part 35 — four levels against one agent, and Phase 6 closed |
| [part-36-render.md](part-36-render.md) | Part 36 — JavaScript-rendered pages |
| [part-37-media.md](part-37-media.md) | Part 37 — an image as a chunk with a caption and a source |
| [part-37-ocr.md](part-37-ocr.md) | Part 37 — images: metadata measured, text a seam |
| [part-38-beir.md](part-38-beir.md) | Part 38 — external datasets, and Phase 7 closed |
| [part-39-closed.md](part-39-closed.md) | Part 39, closed — 10,000 mutated inputs |
| [part-39-safety.md](part-39-safety.md) | Part 39 — the injection surface |
| [part-40-fuzz.md](part-40-fuzz.md) | Part 40 — fuzzing, and the programme closed |

### Everything else (90)

| log | what it covers |
|---|---|
| [ampersand-segmentation.md](ampersand-segmentation.md) | `&` segmentation — a name, or two companies |
| [bug-hunt-wave122.md](bug-hunt-wave122.md) | The bug hunt — 426 lint findings, and the one that mattered |
| [ci-extras.md](ci-extras.md) | Two CI workflows, and why the pair is the check |
| [conflict-detection.md](conflict-detection.md) | Conflict detection — reporting, not resolving |
| [ddg-blocked.md](ddg-blocked.md) | "No results" and "blocked" are different failures |
| [docs-index.md](docs-index.md) | The documentation index, generated |
| [evidence-aggregator.md](evidence-aggregator.md) | A cross-stage evidence aggregator |
| [formula-sheet-qualifier.md](formula-sheet-qualifier.md) | The sheet qualifier on a range |
| [formula-structured.md](formula-structured.md) | Structured table references |
| [gap-1-not-a-gap.md](gap-1-not-a-gap.md) | Gap 1 was not a gap |
| [hybrid-measured.md](hybrid-measured.md) | The hybrid, measured — and it does not pay |
| [ingest-floor.md](ingest-floor.md) | The 120-word floor — harvest keeps it, an explicit ingest does not |
| [languages-and-drive-export.md](languages-and-drive-export.md) | Seven more languages, a user profile directory, and the Drive export |
| [multistep-second-corpus.md](multistep-second-corpus.md) | Does the orchestration win generalise? |
| [name-fix-ampersand.md](name-fix-ampersand.md) | The `&` fix — 0.763 → 0.895 exact |
| [new-profiles-validated.md](new-profiles-validated.md) | The seven new profiles, validated against a sentence each |
| [option-1-real-corpus.md](option-1-real-corpus.md) | Option 1 — a corpus that is not documentation |
| [option-1b-resolution-wired.md](option-1b-resolution-wired.md) | Option 1b — resolution wired into the graph |
| [option-1c-bare-suffix.md](option-1c-bare-suffix.md) | Option 1c — a bare corporate suffix is not a name |
| [option-2-graph-boost.md](option-2-graph-boost.md) | Option 2 — the graph boost, on a corpus that has a graph |
| [option-2b-denser-graph.md](option-2b-denser-graph.md) | Option 2b — a denser graph, and the boost still does nothing |
| [option-3-multistep.md](option-3-multistep.md) | Option 3 — a multi-step goal, and the bug it uncovered |
| [option-3b-dependency-graph.md](option-3b-dependency-graph.md) | Option 3b — the second shape: a dependency graph |
| [option-3c-graph-on-real-goal.md](option-3c-graph-on-real-goal.md) | Option 3c — the graph on the real goal |
| [optional-deps-check.md](optional-deps-check.md) | A static check for optional dependencies |
| [pptx-foreign-writer.md](pptx-foreign-writer.md) | The `.pptx` reader against a foreign writer |
| [pptx-reader.md](pptx-reader.md) | A `.pptx` reader — the writer shipped without one |
| [readme-refresh.md](readme-refresh.md) | The README, refreshed — and guarded |
| [refactor-one-loop.md](refactor-one-loop.md) | Refactor — one loop instead of two |
| [remote-folded.md](remote-folded.md) | `run_remote` folded into the shared loop |
| [remote-registry-test.md](remote-registry-test.md) | A test for the deliberate no-op |
| [rerank-measured.md](rerank-measured.md) | The rerankers, measured against no reranker |
| [second-corpus-arxiv.md](second-corpus-arxiv.md) | A corpus that is not Wikipedia |
| [stage2-pairs.md](stage2-pairs.md) | Stage 2 — the training pairs, and the ceiling that decides whether they are worth it |
| [stage3-trained-reranker.md](stage3-trained-reranker.md) | Stage 3 — a trained reranker, and the weights that explain the null |
| [stage3b-leakage.md](stage3b-leakage.md) | Stage 3b — the leakage I nearly shipped, and the feature that beat the model |
| [stage4-gates.md](stage4-gates.md) | Stage 4 — the five gates, and the candidate they reject |
| [stage5-tiebreak.md](stage5-tiebreak.md) | Stage 5 — the tiebreak, and the conclusion it forces |
| [stage6-confidence.md](stage6-confidence.md) | Stage 6 — where the errors live, and why gating cannot find them |
| [technical-predicates.md](technical-predicates.md) | A predicate set for technical prose |
| [third-corpus-news.md](third-corpus-news.md) | A third corpus: news, and the limit it found |
| [tokenizer-stage1.md](tokenizer-stage1.md) | Stage 1 — the tokenizer, and the silent fallback that blocked it |
| [v3-audit.md](v3-audit.md) | V3, audited before V4 starts |
| [v4-part-41-beir.md](v4-part-41-beir.md) | V4 Part 41 — BEIR on a real dataset |
| [v4-part-42-embedders.md](v4-part-42-embedders.md) | V4 Part 42 — the embedder comparison |
| [v4-part-43-docvqa.md](v4-part-43-docvqa.md) | V4 Part 43 — DocVQA-shaped: a fact inside a document this project wrote |
| [v4-part-44-safety-eval.md](v4-part-44-safety-eval.md) | V4 Part 44 — the safety scanner, measured |
| [v4-part-44b-mention.md](v4-part-44b-mention.md) | Widening the mention rule — 0.20 → 0.00 false positives |
| [v4-part-44c-misses.md](v4-part-44c-misses.md) | The eight misses — 0.60 → 1.00 recall |
| [v4-part-45-heldout.md](v4-part-45-heldout.md) | V4 Part 45 — held-out attacks, and the number that reframes wave 103 |
| [v4-part-45b-normalise.md](v4-part-45b-normalise.md) | Normalising before matching — encoding 1/4 → 4/4 |
| [v4-part-46-planted.md](v4-part-46-planted.md) | V4 Part 46 — planted facts, and a verifier that earns its name |
| [v4-part-47-bias.md](v4-part-47-bias.md) | V4 Part 47 — who the extractor finds, by name shape |
| [v4-part-48-baseline.md](v4-part-48-baseline.md) | V4 Part 48 — the baseline table, and V4 closed |
| [v4-part-49-answers.md](v4-part-49-answers.md) | V4 Part 49 — what `ask` says, measured for the first time |
| [v4-part-50-selection.md](v4-part-50-selection.md) | V4 Part 50 — where the answer is lost |
| [v4-part-51-semantic.md](v4-part-51-semantic.md) | V4 Part 51 — semantic selection, measured, and it does not help |
| [v4-part-52-window.md](v4-part-52-window.md) | V4 Part 52 — the unit, not the scorer |
| [v4-part-53-noise.md](v4-part-53-noise.md) | V4 Part 53 — the benchmark could not see the differences it was measuring |
| [v4-part-54-paired.md](v4-part-54-paired.md) | V4 Part 54 — the paired test, and what it settles |
| [v4-part-55-facts.md](v4-part-55-facts.md) | V4 Part 55 — a checkable answer set, and the 9 items that were wrong |
| [v4-part-56-identifier.md](v4-part-56-identifier.md) | V4 Part 56 — preferring the identifier, and what one question is worth |
| [v4-part-57-bigger-set.md](v4-part-57-bigger-set.md) | V4 Part 57 — a 400-item set, and the first default earned by evidence |
| [v4-part-58-scope.md](v4-part-58-scope.md) | V4 Part 58 — the scope of the identifier bonus, measured |
| [v4-part-59-prose-signal.md](v4-part-59-prose-signal.md) | V4 Part 59 — the prose signal, and why a bonus that fires on everything ranks nothing |
| [v4-part-60-density.md](v4-part-60-density.md) | V4 Part 60 — measure the density before building the signal |
| [v4-part-61-falsified.md](v4-part-61-falsified.md) | V4 Part 61 — the prediction failed, and that is the result |
| [v4-part-62-settled.md](v4-part-62-settled.md) | V4 Part 62 — the 2,000-item set, and the falsification that was itself wrong |
| [v4-part-63-band-signal-can-hurt.md](v4-part-63-band-signal-can-hurt.md) | V4 Part 63 — a signal in the density band that makes things worse |
| [v4-part-65-quantity.md](v4-part-65-quantity.md) | V4 Part 65 — a question-dependent signal: two conditions solved, one still fails |
| [v4-part-66-shape.md](v4-part-66-shape.md) | V4 Part 66 — two structural hypotheses, both wrong |
| [v4-part-67-cross-encoder.md](v4-part-67-cross-encoder.md) | V4 Part 67 — the cross-encoder, and why the proxies were better |
| [v4-part-68-union.md](v4-part-68-union.md) | V4 Part 68 — the union hybrid, and the rule that covers both hybrids |
| [v4-part-69-intervals.md](v4-part-69-intervals.md) | V4 Part 69 — no rate leaves the registry without its interval |
| [v4-part-70-precise-headline.md](v4-part-70-precise-headline.md) | V4 Part 70 — the headline is the most precise number, not the highest |
| [v4-part-71-more-items.md](v4-part-71-more-items.md) | V4 Part 71 — doubling the fact set, and the number that moved down |
| [v4-part-72-bias-check.md](v4-part-72-bias-check.md) | V4 Part 72 — did the new facts inflate the bonus? |
| [v4-part-73-defaults-verified.md](v4-part-73-defaults-verified.md) | V4 Part 73 — every default, verified on the fact set |
| [wave156-training-folder.md](wave156-training-folder.md) | Wave 156 — the training folder |
| [wave164-training-record.md](wave164-training-record.md) | Wave 164 — the training record, on one page |
| [wave165-synthesis-updated.md](wave165-synthesis-updated.md) | Wave 165 — the synthesis now reflects the arc that tested it |
| [wave167-seam-audit.md](wave167-seam-audit.md) | Wave 167 — re-testing the five blocked seams, and one wall moved |
| [wave169-part79.md](wave169-part79.md) | Part 79 — the fact set grows to 45, and a guard that counted decimals as identifiers |
| [wave170-part79b.md](wave170-part79b.md) | Part 79 (cont.) — 57 items, and the number that keeps falling |
| [wave171-convergence.md](wave171-convergence.md) | Part 79 (cont.) — 69 items, and the number stops falling |
| [wave173-part79-done.md](wave173-part79-done.md) | Part 79 complete — 86 items, ±0.10, and the convergence that was not one |
| [wave174-part80.md](wave174-part80.md) | Part 80 — 110 items, and the falls are a corpus effect |
| [wave175-per-document.md](wave175-per-document.md) | Per document — the spread is in retrieval, and it is enormous |
| [wave176-two-failure-modes.md](wave176-two-failure-modes.md) | Per document — two failure modes, and they live in different documents |
| [work-register-generated.md](work-register-generated.md) | The work register: status by hand, list generated |

<!-- end generated -->
