# The review schedule — file by file, in order

You asked for a full review from scratch, a run book, and the gaps named. This is the
**schedule**; `QUICKSTART.md` is the run book. The audit below was run on a fresh clone.

## Part 0 — what was verified just now

| check | result |
|---|---|
| `pip install -e .` on a fresh clone | **ok** |
| `vrusha doctor` | **ok** — 10 checks, one expected `[FAIL]` (torch) |
| `vrusha ingest --dir` on 25 files | **24 stored, 273 chunks, 1 refused** by the secrets gate |
| the database | **one file**, `vrusha.db`, 1.99 MB, **14 tables** |
| `vrusha query` | **ok** — returns scored passages with sources |
| `vrusha ask` | **ok** — extractive answer with `[1] [2] [3]` citations |
| **every one of 13 non-network CLI commands** | **exit 0**, each with a helpful message when empty |
| committed build artifacts (`egg-info`) | **none** — `.gitignore` is correct |
| empty or stub Python files | **none** |

**The repository is not broken.** It installs, ingests, searches, answers and reports.

## Part 1 — the review, in the order it should be done

Each row is one sitting. **Read the file, then run its tests, then run its command.**

### Sitting 1 — the spine (start here, everything depends on it)

| # | file | what to check |
|---|---|---|
| 1 | `vrusha/config.py` | every `paths` key resolves; `ensure_dirs` is safe twice |
| 2 | `vrusha/store/db.py` | the schema creates on an empty file; `check_same_thread` default is right |
| 3 | `vrusha/ingest.py` | the **120-word floor** (wave 99) — is it right for documents? |
| 4 | `vrusha/store/query.py` | fusion, failover, and that a hit is never invented |
| 5 | `vrusha/cli.py` | every subcommand maps to a real function; `--help` is honest |

### Sitting 2 — the document layer (Phase 1)

| # | file | what to check |
|---|---|---|
| 6 | `vrusha/docs/read.py` | all four suffixes readable; a bad file gives a reason |
| 7 | `vrusha/docs/docx.py` | headings, bold, tables; `dropped` lists what it ignored |
| 8 | `vrusha/docs/xlsx.py` | types; **a formula is never evaluated** |
| 9 | `vrusha/docs/pptx.py` | the reader against LibreOffice (wave 113) |
| 10 | `vrusha/docs/pdf.py` | wrapping, page numbers, form appearance streams |
| 11 | `vrusha/docs/formula.py` | `Table1[Cost]`, the sheet qualifier, no `eval` |
| 12 | `vrusha/docs/redact.py` | longest-name-first; **`leaked_in_pdf=0`** |

### Sitting 3 — the graph and the prose

| # | file | what to check |
|---|---|---|
| 13 | `vrusha/store/prose.py` | the `&` fix; the run-boundary weakness (still open) |
| 14 | `vrusha/store/edges.py` | 12 predicates; which corpus each fires on |
| 15 | `vrusha/store/entities.py` | the conservative rule that refuses a bare suffix |
| 16 | `vrusha/store/graphboost.py` | **off by default, and measured as useless** |

### Sitting 4 — the agent layer

| # | file | what to check |
|---|---|---|
| 17 | `vrusha/orchestrator.py` | one loop, three shapes; the thread-local store |
| 18 | `vrusha/store/compaction.py` | declines when it would grow the text |
| 19 | `vrusha/store/evidence.py` | conflicts reported, never resolved |
| 20 | `vrusha/remote.py` | the registry no-op, and its test |

### Sitting 5 — the measurements

| # | file | what to check |
|---|---|---|
| 21 | `vrusha/evaluate.py` | metrics computed by hand once |
| 22 | `vrusha/eval_sets/*.py` | six sets; each says what it does not measure |
| 23 | `bench/registry.py` | 52 benchmarks, all registered, all runnable |
| 24 | `docs/benchmarks/` | 49 reports; every number has a machine |

### Sitting 6 — the guards

| # | file | what to check |
|---|---|---|
| 25 | `tests/test_docs_index.py` | the index cannot fall behind |
| 26 | `tests/test_optional_deps.py` | an unguarded optional import fails locally |
| 27 | `tests/test_ci_workflows.py` | the minimal workflow stays minimal |
| 28 | `.github/workflows/` | two workflows, both green |

## Part 2 — the gaps this audit already found

| # | gap | severity |
|---|---|---|
| ~~1~~ | ~~`vrusha.egg-info/` in the working tree~~ — **was never a gap**: `.gitignore:20` already covers it, nothing is tracked, and the tree is clean after `pip install -e .`. Guarded by `tests/test_gitignore.py` | ❌ not a gap |
| ~~2~~ | ~~`docs/work/README.md` is hand-maintained~~ — **closed in wave 118**: the status stays hand-written, the list of 79 logs is generated and tested | ✅ |
| ~~3~~ | ~~no test runs the CLI end to end~~ — **closed in wave 115**: `tests/test_cli_e2e.py`, 10 tests | ✅ |
| ~~4~~ | ~~the 120-word ingest floor refuses a one-line document~~ — **closed in wave 116**: harvest keeps 120, `ingest --dir` uses 5 | ✅ |
| ~~5~~ | ~~`&` segmentation open~~ — **closed in wave 120**: joins a one-word left side, splits otherwise; `Procter & Gamble` still wrong, and named | ✅ |
| ~~6~~ | ~~no third corpus source~~ — **closed in wave 119**: 15 BBC News articles, and it found that the extractor is capitalisation-only | ✅ |
| 7 | **the `.pptx` reader is untested against PowerPoint itself** | low |
| ~~8~~ | ~~`README.md` was written before 100 waves~~ — **closed in wave 117**: 249 → 1048 tests, three stale denials removed, and a test guards it | ✅ |

**Gap 3 is closed** (`tests/test_cli_e2e.py`, 10 tests) — and closing it found gap 9 below.

## Part 3 — the order to work in

1. ~~**A CLI end-to-end test** (gap 3)~~ — **done in wave 115.**
2. ~~**The 120-word floor** (gap 4)~~ — **done in wave 116.**
3. ~~**`README.md` refresh** (gap 8)~~ — **done in wave 117.**
4. ~~**`docs/work/README.md` generated** (gap 2)~~ — **done in wave 118.**
5. Then the sittings above, in order.

## What this schedule is not

**It is not a promise that each sitting finds a bug.** Roughly half the waves in this
programme found one; the rest confirmed behaviour and recorded what was not measured.
**A sitting that finds nothing is a result**, and the note in `docs/work/` should say so
rather than inventing a finding.


## Added in wave 115 — a gap the CLI test found

| # | gap | severity |
|---|---|---|
| 9 | **`vrusha doctor` exited 1 whenever an *optional* check failed** — so `vrusha doctor && next-step` stopped on a healthy machine without `torch`. Fixed: only a required check failing exits 1, and both directions are tested | **was high, now closed** |
