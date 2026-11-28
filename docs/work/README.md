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
| 37 | multimodal metadata: an image as a chunk with a caption | `[ ]` | **not built** — see below |

### Phase 8 — hardening and honesty

| # | part | status | work log |
|---|---|---|---|
| 38 | injection detection across every ingest path | `[x]` | [part-39](part-39-safety.md) — 42× faster after the gate |
| 39 | fuzzing HTML / PDF / CSV / JSON-LD | `[~]` | [part-40](part-40-fuzz.md) — **44 cases, not 10,000** |
| 40 | the honest comparison table | `[x]` | [part-35](part-35-compare.md) — quality identical, 42 entries |

## Where the register and the plan diverged

This table was written from an **earlier draft** of `PLAN-V3.md` and never reconciled
with the plan that was executed. Waves 52–92 did the work under different numbers, so
for a while this page marked completed parts `[ ]` and carried rows for parts nobody
built. Corrected in wave 93.

| plan part | what the plan asked | what exists |
|---|---|---|
| **33** | `GET /run/<id>`, critical path | **built in wave 93** |
| **37** | image as a chunk with a caption | **not built** — `store/ocr.py` reads an image, but nothing stores it as a chunk with a caption and a source |
| **39** | 10,000 mutated inputs | **44 cases** — the harness is real, the corpus is smaller than the plan asked |

**Two of forty are not done, and one is short of its own target.** That is the honest
state of the programme, and it is stated here rather than in a table that says `[x]`.
