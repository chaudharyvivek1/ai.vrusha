# Part 33 — `GET /run/<id>`, the tree and the critical path

**Wave 93 · `vrusha/orchestrator.py`, `vrusha/serve.py`, `tests/test_orchestrator.py`**

## Why this was built late

`docs/PLAN-V3.md` Part 33 asks for `GET /run/<id>` — the tree, the states and the
**critical path**. It was never built: the waves numbered 31–35 in this repository did
the loop, the pool, remote agents, the loop over HTTP and the comparison, and Part 33's
row stayed `[ ]` in `docs/work/README.md` while everything around it was marked done.

**The checklist was written from an earlier draft of the plan and never reconciled with
the plan that was executed.** Correcting it (below) is what found this.

## What was built

**`critical_path(tasks)`** — `[(name, [after...], seconds)]` → the longest chain by
duration:

```
a(3s) -> c(5s) -> d(1s)   = 9s     <- the critical path
a(3s) -> b(2s) -> d(1s)   = 6s
```

That is the number that says **where to spend effort**: shortening `b` changes nothing.

**`run_view(board, claims, run)`** — the tasks, their states, and the path.

**`GET /run/<id>`** — the same, over HTTP.

## The honest limit, named in the payload

```json
{"critical_path": [...], "path_basis": "sequence, not wall clock"}
```

The board records entries in order but **does not store a timestamp per entry**, so the
path is the longest chain **by sequence**, not by elapsed time. It says which tasks are
on the chain; it cannot say how many seconds each took.

Returning a field called `critical_path` without that caveat would be the kind of
well-formed-and-wrong output this project has been catching all along — so the caveat
travels **in the response**, not only in this log.

## What the checklist correction found

Reading the work folder for pending items turned up more than unchecked boxes:

| finding | what it means |
|---|---|
| 15 parts marked `[ ]` that were **done** | waves 52–92 did the work under different numbers |
| 2 rows for parts **nobody built** under those numbers | the table was from an earlier draft |
| **Part 37 (multimodal metadata) genuinely not built** | `store/ocr.py` reads an image; nothing stores it as a chunk with a caption and a source |
| **Part 39 is short of its target** | the plan asked for **10,000** mutated inputs; wave 64 has **44** |

**Two of forty parts are not done, and one is short of its own target.** That is now
stated in `docs/work/README.md` instead of hidden behind `[x]`.

## Errors found and fixed

**One, in the correction itself:** the first pass replaced the Phase 5–8 section but left
the old tables below it, so the file briefly contained both the corrected rows and the
stale ones. Caught by counting `[ ]` after the edit — 18 remained when 2 were expected.

## Checklist

- [x] the critical path is the longest chain by duration (tested, including a diamond)
- [x] independent tasks give a path of one (tested)
- [x] an empty graph gives no path (tested)
- [x] a cycle is refused rather than recursed (tested)
- [x] the run view lists every task and its state (tested)
- [x] a failure is counted (tested)
- [x] an unknown run gives an empty view (tested)
- [x] `GET /run/<id>` answers over HTTP
- [x] **the path's basis is named in the payload** (tested)
- [x] the checklist corrected, with the two genuinely missing parts stated
