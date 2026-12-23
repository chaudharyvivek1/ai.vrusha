# Handoff — 2026-12-23T05:29:30Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 2 |
| open tasks | 5 |
| done | 2 |
| failed | 0 |
| notes | 6 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 2** · done · hour-05 — verified the loop end to end from a bare clone: store restored to manifest, cycle opened, task claimed, 1402 tests green, JSON server read path live
- **cycle 1** · done · bootstrap — goal, branch, plan and prompt recorded in meta; 5 tasks queued for the loop

## Next task

- `m0-hour-guard` — Stop a second clone from running the same hour (priority 90, 0 attempt(s))

cycle 2 was closed twice: two sandboxes started within two minutes, each with its own brain.db, and claim() is atomic per store, not per branch, so both took m0-first-cycle. Add a guard the hour runs first: after 'git pull', read brain/state/snapshot.json from origin/ai-dev and refuse to start when its newest cycle's started_at falls inside this hour (or when its generated_at is newer than the local clone), exiting 0 with 'this hour is already claimed by cycle <n>' so the scheduler does not retry. Keep it read-only: no writes, no cycle opened, so a refused hour leaves no trace beyond a log line. Also make 'cycle begin' refuse a cycle_no that already exists in the imported store.

## Still open

- `m1-ingest-10k` · pending · Ingest 10k chunks, prove refs de-duplication
- `m2-tokenizer` · pending · Train the 8192 BPE and prove round-trip
- `m3-dataset` · pending · Shards plus a seeded held-out split
- `m0-import-check` · pending · Make brain import verify the manifest before trusting it

## Newest notes

### hour-05 ran twice, and cycle 2 was closed by both runs  ·  cycle None

Two clones ran the same hour: one 05:16:46-05:18:03 (pushed 3d5b8c3, closed cycle 2 and m0-first-cycle after verifying the loop by hand from a bare clone) and this one from 05:18:52. Both claimed m0-first-cycle, because claim() is atomic inside one store and the two runs had separate brain.db files — the lease protects a store, not a branch. Resolution: the earlier cycle 2 stands, its summary is untouched, and this run's work was recorded onto cycle 2 as notes, metrics and tasks rather than opening a cycle 3 (cycle numbers are dense and cycle 3 belongs to the next hour). Second finding from the same push: 3af7870 added docs/DRIVE.md and edited MASTER-PROMPT.md without regenerating docs/README.md, so ai-dev was RED on arrival — 2 failed in tests/test_docs_index.py (33 vs 34 design documents). Repaired in its own commit with 'python tools/docs_index.py'; the suite is green again. Any hour that clones must run pytest BEFORE it trusts the branch, not only after its own change.

### A fresh clone can continue, and now a test says so  ·  cycle None

tests/test_brain_fresh_clone.py (6 tests) turns M0's acceptance clause from a hand check into an hourly one: every file named in brain/state/snapshot.json still hashes to its manifest sha256; each manifest count equals the rows actually in that file; importing brain/state into an empty db reproduces every count including blobs and addresses; 'python -m brain status' on the imported store reports the manifest's cycle number; a task that was done before the clone is not handed out again while the pending one is claimable by the new agent (attempts=1); the goal survives. Detail the next hour cannot re-derive: db.count() REFUSES the events table (no deleted_at, append-only by design), so any count check over a full snapshot needs raw SELECT COUNT(*) FROM events — that is what db.summary() does and what the test helper now does.

### The snapshot could be written but not read  ·  cycle None

The first scheduled hour found no brain.db (it is gitignored, correctly) and no way to rebuild one, so it ran at cycle_no 0 and the journal went from 3 entries to 1. The tasks survived because the agent re-created them by hand from tasks.json, and it recorded the gap in its own note.

Fixed: brain/export.py gained import_snapshot(), `python -m brain import --dir` replays one or more snapshots oldest-first, and export writes full history plus a manifest with a sha256 per file. Cycle 1 and its two journal entries are restored from the delivered pre-run snapshot. The scheduled hour is NOT recorded as a cycle, because its start time is unknown and inventing one would be worse than the gap.

### The goal is now in meta, and doctor was red on a CPU box  ·  cycle None

m0-set-goal: 'python -m brain goal set --text ...' writes meta.goal; 'goal show' reads it; an empty or whitespace goal exits 2 and writes nothing. status/handoff pick it up through db.summary(). Second thing found: the baseline suite was NOT green on a clean clone — 2 failed in tests/test_cli_e2e.py (test_doctor_exits_zero_*) because vrusha/doctor.py reported the optional 'tokenizers' fallback as a REQUIRED check, so 'vrusha doctor' exited 1 on any CPU-only box without the HF package. Its own consequence line says the pure-python BPE is correct, so the check is now optional=True in both branches; a new test pins that. Third: brain has no CLI verb that opens or closes a cycle (cycle.begin/end exist only in Python), so this hour ran at cycle_no 0 — that is exactly what m0-first-cycle must fix.

### The loop starts here  ·  cycle None

Branch ai-dev, state in brain/state, mirror in Drive VrushaBrain/. The next hour runs `python -m brain handoff` and claims m0-first-cycle.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.9958 ratio | 1414 | [0.9908, 0.9981] |
| fresh_clone_rows_imported | 1.0 ratio | 17 | [0.8157, 1.0] |
| suite_pass_rate | 0.9957 ratio | 1397 | [0.9907, 0.998] |
| suite_failing | 0.0 tests | 1397 | [0.0, 0.0027] |
| bootstrap_tasks_queued | 5.0 tasks | 5 |  |
| suite_pass_rate | 0.9957 | 1408 | [0.9907, 0.998] |
