# Handoff — 2026-12-23T05:18:52Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 2 |
| open tasks | 3 |
| done | 2 |
| failed | 0 |
| notes | 4 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 2** · done · hour-05 — verified the loop end to end from a bare clone: store restored to manifest, cycle opened, task claimed, 1402 tests green, JSON server read path live
- **cycle 1** · done · bootstrap — goal, branch, plan and prompt recorded in meta; 5 tasks queued for the loop

## Next task

- `m1-ingest-10k` — Ingest 10k chunks, prove refs de-duplication (priority 80, 0 attempt(s))

Ingest 10k chunks into the addressed store. Prove identical bytes give one blob and a refs counter of 2. Record chunks/s and peak RSS.

## Still open

- `m2-tokenizer` · pending · Train the 8192 BPE and prove round-trip
- `m3-dataset` · pending · Shards plus a seeded held-out split

## Newest notes

### The loop runs end to end from a bare clone  ·  cycle None

Cycle 2 on ai-dev, run from a fresh clone with no brain.db: import --dir brain/state reproduced the manifest exactly (meta 1, cycles 1, tasks 5, notes 3, metrics 3, events 5), cycle begin opened cycle_no 2, claim leased m0-first-cycle until 06:16Z with attempts=1. pytest tests/ -q: 1402 passed, 6 skipped, 0 failed of 1408 in 58.5s. The JSON server on 127.0.0.1:8791 answered /state, /tasks, /notes, /metrics and /handoff with 200. So the three things the first scheduled hour lacked - a rebuildable store, a cycle to open, and a readable read path - are all present and exercised, not just implemented. Remaining risk is not the loop, it is that the queue drains: 4 open tasks, and m0-first-cycle was the one that proved it.

### The loop starts here  ·  cycle None

Branch ai-dev, state in brain/state, mirror in Drive VrushaBrain/. The next hour runs `python -m brain handoff` and claims m0-first-cycle.

### The goal is now in meta, and doctor was red on a CPU box  ·  cycle None

m0-set-goal: 'python -m brain goal set --text ...' writes meta.goal; 'goal show' reads it; an empty or whitespace goal exits 2 and writes nothing. status/handoff pick it up through db.summary(). Second thing found: the baseline suite was NOT green on a clean clone — 2 failed in tests/test_cli_e2e.py (test_doctor_exits_zero_*) because vrusha/doctor.py reported the optional 'tokenizers' fallback as a REQUIRED check, so 'vrusha doctor' exited 1 on any CPU-only box without the HF package. Its own consequence line says the pure-python BPE is correct, so the check is now optional=True in both branches; a new test pins that. Third: brain has no CLI verb that opens or closes a cycle (cycle.begin/end exist only in Python), so this hour ran at cycle_no 0 — that is exactly what m0-first-cycle must fix.

### The snapshot could be written but not read  ·  cycle None

The first scheduled hour found no brain.db (it is gitignored, correctly) and no way to rebuild one, so it ran at cycle_no 0 and the journal went from 3 entries to 1. The tasks survived because the agent re-created them by hand from tasks.json, and it recorded the gap in its own note.

Fixed: brain/export.py gained import_snapshot(), `python -m brain import --dir` replays one or more snapshots oldest-first, and export writes full history plus a manifest with a sha256 per file. Cycle 1 and its two journal entries are restored from the delivered pre-run snapshot. The scheduled hour is NOT recorded as a cycle, because its start time is unknown and inventing one would be worse than the gap.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.9957 | 1408 | [0.9907, 0.998] |
| bootstrap_tasks_queued | 5.0 tasks | 5 |  |
| suite_failing | 0.0 tests | 1397 | [0.0, 0.0027] |
| suite_pass_rate | 0.9957 ratio | 1397 | [0.9907, 0.998] |
