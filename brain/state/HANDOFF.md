# Handoff — 2026-12-23T05:40:35Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 3 |
| open tasks | 5 |
| done | 3 |
| failed | 0 |
| notes | 8 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 3** · done · hour-05 — m0-hour-guard: read-only hour guard on the branch plus CycleExists backstop; 1424 passed, 6 skipped, 0 failed of 1430
- **cycle 2** · done · hour-05 — verified the loop end to end from a bare clone: store restored to manifest, cycle opened, task claimed, 1402 tests green, JSON server read path live
- **cycle 1** · done · bootstrap — goal, branch, plan and prompt recorded in meta; 5 tasks queued for the loop

## Next task

- `m0-wire-guard` — Call the hour guard from STEP 1 of the hour (priority 95, 0 attempt(s))

brain/guard.py is written and tested but nothing runs it. docs/MASTER-PROMPT.md STEP 1 must gain one line after 'git pull --rebase origin ai-dev': run 'python -m brain guard --strict' and, on rc 3, print the refusal and exit 0 without restoring the store or opening a cycle. This is a master-lane edit because the prompt is pasted into the cron; the builder must not edit crons. Do not relax the guard's clock-hour test to make hand-run hours pass - it is one run per UTC clock hour by design.

## Still open

- `m1-ingest-10k` · pending · Ingest 10k chunks, prove refs de-duplication
- `m2-tokenizer` · pending · Train the 8192 BPE and prove round-trip
- `m3-dataset` · pending · Shards plus a seeded held-out split
- `m0-import-check` · pending · Make brain import verify the manifest before trusting it

## Newest notes

### The hour now asks the branch whether it is already taken  ·  cycle None

m0-hour-guard: brain/guard.py adds 'python -m brain guard' (also 'python -m brain.guard'), read-only by construction. It runs 'git show <ref>:brain/state/snapshot.json' and ':brain/state/cycles.json' and refuses on two conditions, checked in this order: (1) the newest non-deleted cycle on the ref has started_at inside the current UTC hour -> status refused, cycle_no set, reason exactly 'this hour is already claimed by cycle N'; (2) the ref's snapshot generated_at is strictly newer than the local brain/state/snapshot.json -> refused, because this clone pulled before the other one pushed. A refusal exits 0 (scheduler must not retry) unless --strict, which exits 3. The CLI dispatches guard BEFORE db.init, so a refused hour does not even create brain.db - tests/test_brain_hour_guard.py::test_the_guard_creates_no_database asserts the file is absent afterwards. Second half: cycle.begin() now takes an optional cycle_no and raises cycle.CycleExists when that number is already in the store, with the SELECT and INSERT in one BEGIN IMMEDIATE; the CLI turns it into exit 4. Verified on the live branch: 'python -m brain guard' against origin/ai-dev at 05:39Z returned refused, cycle 2 (started 05:16:46Z) - i.e. this very hour was the duplicate the task was written about, and the guard would have stopped it had it existed at 05:37.

### The guard is not wired into the hour yet, and the master lane owns that edit  ·  cycle None

brain/guard.py exists and is tested, but nothing calls it: the hour's steps live in docs/MASTER-PROMPT.md, which the master lane pastes into the cron, and the builder lane must not edit a cron prompt. So the guard is dormant until the master adds one line to STEP 1: after 'git pull --rebase origin ai-dev', run 'python -m brain guard --strict' and exit 0 on rc 3 (refused) before restoring the store. Queued as m0-wire-guard (priority 95) with that exact text in its spec. Second thing the next hour should know: the guard's hour test is the CLOCK hour, so a retried run at :37 in an hour where a run already started at :16 is refused even though it would have claimed a different task. That is the specified behaviour (one run per clock hour) and the scheduler fires at :00, so it is only a false positive for hand-run hours - do not 'fix' it by relaxing the check.

### The loop runs end to end from a bare clone  ·  cycle None

Cycle 2 on ai-dev, run from a fresh clone with no brain.db: import --dir brain/state reproduced the manifest exactly (meta 1, cycles 1, tasks 5, notes 3, metrics 3, events 5), cycle begin opened cycle_no 2, claim leased m0-first-cycle until 06:16Z with attempts=1. pytest tests/ -q: 1402 passed, 6 skipped, 0 failed of 1408 in 58.5s. The JSON server on 127.0.0.1:8791 answered /state, /tasks, /notes, /metrics and /handoff with 200. So the three things the first scheduled hour lacked - a rebuildable store, a cycle to open, and a readable read path - are all present and exercised, not just implemented. Remaining risk is not the loop, it is that the queue drains: 4 open tasks, and m0-first-cycle was the one that proved it.

### The loop starts here  ·  cycle None

Branch ai-dev, state in brain/state, mirror in Drive VrushaBrain/. The next hour runs `python -m brain handoff` and claims m0-first-cycle.

### The goal is now in meta, and doctor was red on a CPU box  ·  cycle None

m0-set-goal: 'python -m brain goal set --text ...' writes meta.goal; 'goal show' reads it; an empty or whitespace goal exits 2 and writes nothing. status/handoff pick it up through db.summary(). Second thing found: the baseline suite was NOT green on a clean clone — 2 failed in tests/test_cli_e2e.py (test_doctor_exits_zero_*) because vrusha/doctor.py reported the optional 'tokenizers' fallback as a REQUIRED check, so 'vrusha doctor' exited 1 on any CPU-only box without the HF package. Its own consequence line says the pure-python BPE is correct, so the check is now optional=True in both branches; a new test pins that. Third: brain has no CLI verb that opens or closes a cycle (cycle.begin/end exist only in Python), so this hour ran at cycle_no 0 — that is exactly what m0-first-cycle must fix.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.9958 ratio | 1430 | [0.9909, 0.9981] |
| hour_guard_cases_passing | 1.0 ratio | 16 | [0.8064, 1.0] |
| suite_pass_rate | 0.9957 | 1408 | [0.9907, 0.998] |
| bootstrap_tasks_queued | 5.0 tasks | 5 |  |
| suite_failing | 0.0 tests | 1397 | [0.0, 0.0027] |
| suite_pass_rate | 0.9957 ratio | 1397 | [0.9907, 0.998] |
| fresh_clone_rows_imported | 1.0 ratio | 17 | [0.8157, 1.0] |
| suite_pass_rate | 0.9958 ratio | 1414 | [0.9908, 0.9981] |
