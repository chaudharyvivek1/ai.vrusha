# MASTER-PLAN-V6 — the ecosystem, built one hour at a time

**Written 2026-12-23.** Branch `ai-dev`. This plan starts from what is actually in
the repository, because V3, V4 and V5 are complete and a plan that ignores them
would rebuild them.

---

## Part 1 — Where this is standing

| | |
|---|---|
| `main` | Vrusha 0.1.0, 596 files, ~47,800 lines of Python, 1,215 tests |
| pipeline | harvest → store → passes → tokenize → dataset → train → generate |
| plans | V3 (40/40), V4 (36 waves, overshot by 28), V5 (in `docs/PLAN-V5.md`) |
| hardware target | CPU only, no GPU, 2 cores, ~2 GB RAM |
| agent fabric | designed in `docs/AGENTS.md`, blackboard running (`docs/BOARD.md`) |
| Drive | `vrusha-data` holds the built database and three zips (`docs/DRIVE-SYNC.md`) |

**What Vrusha already is:** a retrieval engine with an addressed store, a
blackboard, a claims table, a JSON server (`vrusha/serve.py`), an orchestrator
(`vrusha/orchestrator.py`) and a tiny-model training path.

**What it is not, and what this plan adds:** a system that keeps working while
nobody is watching. Every previous wave needed a person to say "continue". The
hourly loop is the change, and `brain/` is its store.

---

## Part 2 — The three decisions that shape everything

### 2.1 Two databases, and which one owns the truth

The instruction was: SQLite is the permanent store; the JSON server is called
first; relations are computed in the JSON layer; the same data is never
duplicated.

| layer | owns | never does |
|---|---|---|
| **SQLite** (`brain/state/brain.db`) | every fact, every number, every address | get hard-deleted, or hold a relation that could be derived |
| **JSON server** (`python -m brain serve`, port 8788) | the read path and the derived view | write a fact of its own, or be the only copy of anything |

**Why the split is not arbitrary.** SQLite gives one writer, atomic claims and an
indexed range scan; those are exactly the properties a queue and an address
registry need. The JSON layer gives a schema-less shape that a sub-agent in
another process can read without linking the Python package; that is exactly what
a worker needs. Putting the queue in JSON would lose atomicity. Putting derived
relations in SQLite would store the same fact twice and let the two copies drift.

**Derived, not stored:** every relation in the JSON layer is computed from rows on
request. If a derived value is ever written back, it goes in as a *new* row with a
`cycle_no`, never as an update to an old one.

### 2.2 No hard delete, ever

`brain/schema.sql` gives `deleted_at` to every table that holds a record, and
`brain/db.py` has no delete function to call by mistake. `soft_delete()` writes a
timestamp, `restore()` clears it, `count(include_deleted=True)` still sees it.

The reason is the loop itself. An hourly agent has no memory of why a row exists.
A hard delete by hour 41 destroys something hour 7 established, and no later hour
can tell the difference between "never known" and "removed". A soft delete is
recoverable from the store alone.

`events` has no `deleted_at` on purpose: an event is a thing that happened, and
history is not editable.

### 2.3 Content-addressed storage, and an address that never moves

`blobs` is keyed by SHA-256, so the same document stored twice is one row and a
`refs` counter. `addresses` maps a stable name (`doc:12`, `chunk:12:0`) onto one
blob.

**The rule that matters:** writing an existing address with *different* bytes
raises `AddressConflict`. A citation that quietly changed what it cites is worse
than a failed write, and a silent re-point is exactly the failure a long-running
loop produces.

---

## Part 3 — The model, from scratch, on a CPU

Vrusha stays as the reference and the retrieval half. The model is new, in
`model/`, and `model/SPEC.md` is its contract. **`docs/SCOPE.md` is the boundary**
and it is not negotiable by an hour: it says with arithmetic what this system can
win at and what the hardware makes impossible, so that no future hour spends its
budget chasing a target that cannot be reached from a 2-core box. The short version:

| | |
|---|---|
| shape | decoder-only transformer, RMSNorm, RoPE, SwiGLU, grouped-query attention, tied embeddings |
| size | three presets: **8M** (phone, 2 GB), **35M** (laptop), **90M** (workstation, small GPU) |
| tokenizer | byte-level BPE, vocab 8,192, trained on the harvested corpus |
| training | one pass, gradient accumulation, AdamW, cosine decay, fp32 on CPU |
| inference | int8 quantised weights, KV cache sized for 2–4k context |
| knowledge | **not** in the weights. Facts live in the store and arrive by retrieval; the model is asked to compose, not to remember |

**Why it is built this way.** A 35M model cannot hold a corpus. Training it to try
is how small models get made useless: it memorises a little of everything and
answers nothing. The store already does recall — `vrusha ask` works today with no
model at all — so the model's job is the part retrieval cannot do: turn retrieved
passages into an answer, and refuse when they do not support one.

**The three device tiers are one checkpoint, not three.** Quantisation is a
post-training step: fp32 for training, int8 for the 2 GB tier, and the same file
serves a large GPU at batch 32. One artefact, three deployment shapes.

**Benchmarks.** No chasing saturated leaderboards — `docs/MASTER-PLAN.md` Part A
already established that OSWorld-Verified, WebArena, GAIA and τ²-bench sit at or
above human baseline in late 2026, and that SWE-bench Verified is contaminated.
The suite that decides whether this model is getting better is:

1. **held-out answer accuracy** on the repo's own 1,259-question prose set and
   400-question identifier set, with a 95% interval, against the extractive
   baseline that already scores 0.149 and 0.168;
2. **refusal rate** on questions the store cannot support — a model that answers
   those is worse than one that says "not in the corpus";
3. **tokens per second and peak RSS** on the 2-core box, because a model that
   cannot run on the target machine has no score.

Every number is written with `n`, `ci_low` and `ci_high`, because a bare number is
not a result. That is a column constraint in `brain/schema.sql`, not a convention.

---

## Part 4 — Milestones

Each milestone is a set of tasks in the brain's queue, each task is one hour, and
each has an acceptance test that fails today. Nothing is marked done on the
strength of a summary.

| # | milestone | acceptance test | hours |
|---|---|---|---|
| **M0** | the loop exists | `python -m brain status` reports a cycle; a task survives a fresh clone | 2 |
| **M1** | corpus in the store | 10k chunks ingested, addressed, `refs` de-duplication proven | 6 |
| **M2** | tokenizer | 8,192-token BPE trained, round-trip exact on 100k bytes | 4 |
| **M3** | dataset | shards + a fixed held-out split, reproducible from a seed | 3 |
| **M4** | the 8M preset trains | 40 steps on CPU, loss falls, checkpoint reloads and generates | 6 |
| **M5** | the 35M preset trains | full run inside the hour budget, resume from checkpoint | 8 |
| **M6** | quantise | int8 weights, ≤ 1.5% accuracy drop against fp32 | 4 |
| **M7** | answer | beats the 0.149 extractive baseline with a non-overlapping interval | 8 |
| **M8** | refuse | ≥ 90% refusal on unanswerable questions, ≤ 10% on answerable | 4 |
| **M9** | serve | `/ask` answers in < 2 s on the 2-core box, RSS < 1.5 GB | 4 |

**49 hours of work, one task an hour.** The loop runs unattended; a person reads
`HANDOFF.md` when they want to, not because the next hour needs them.

---

## Part 5 — The agents, and how many actually run

`docs/AGENTS.md` designs four levels and asks for 64 concurrent agents. The
arithmetic there is the reason that number is a ceiling on *tasks*, not on live
windows: this machine has ~2 GB of RAM.

**So the concurrency budget is explicit, and small.**

| level | who | how many at once | does |
|---|---|---|---|
| L1 | super | 1 | owns the goal, the budget and the order. Does no work. |
| L2 | admin | 4 | DATA · MODEL · EVAL · OPS — each owns a domain and reports up |
| L3 | parent | 1 | exactly one per hour: the claimed task |
| L4 | sub | ≤ 3 | narrow, short-lived: fetch, clean, measure, write |

**Why 1 parent per hour.** The hour is the unit of work and the lease is one hour.
Two parents on two tasks in the same hour would both commit to the same branch and
the second would have to rebase a training run.

**Why ≤ 3 subs.** Two cores. One of them is usually training, and a training
process that is descheduled to make room for a documenter takes twice as long for
no gain. The subs are I/O-shaped — fetch, write, measure — so three is the point
where the cores are fed and not oversubscribed.

**How they talk.** Not through prompts. Through the store: `board`/`events` for
findings, `notes` for handoff, `tasks` for work, `blobs`/`addresses` for anything
that is a file. A sub-agent's output that is not in the store did not happen.

**The one thing a sub-agent may not do.** Write to `tasks` or `cycles`. Only the L3
parent claims and completes, because only it holds the lease.

---

## Part 6 — The Drive folder

`VrushaBrain/` on Drive, and it is described folder by folder in `docs/BRAIN.md`.
The rule that keeps it from becoming a mess is one sentence:

> **Git is the truth. Drive is the mirror and the archive.**

Concretely: `brain/state/*.json` and `HANDOFF.md` are committed to `ai-dev`, so a
fresh sandbox can clone and know everything. The same files are copied to Drive so
a person can read them on a phone. The database file lives on Drive and never in
git, because a committed database is a committed corpus that grows history by
megabytes forever — the reason already written in `docs/DRIVE-SYNC.md`.

### What the first scheduled hour taught us

The loop ran at 04:33 on 2026-12-23, and it found a hole in revision 1 of this plan
that no amount of reading the code would have found.

**The snapshot could be written and not read.** `brain.db` is gitignored — correct,
for the reason above — so a fresh clone has no store. There was no import path. The
hour therefore ran at `cycle_no 0`, and the journal went from three entries to one.
Nothing raised. The agent noticed part of it (it wrote in its own note that `brain`
had no CLI verb to open or close a cycle) and reconstructed the tasks by hand from
`tasks.json`.

Three things follow, and all three are now in the code and in the prompt:

1. **`python -m brain import --dir brain/state` is step one of every hour**, and
   `snapshot.json` carries the row counts and a sha256 per file so a short import is
   visible rather than silent. The hour stops if the counts disagree.
2. **`cycle begin` / `cycle end` are CLI verbs.** A record that exists only as a
   Python function does not exist for a shell-driven hour.
3. **The snapshot is the state and the database is a cache of it.** That is the
   only framing in which ignoring `*.db` is safe, so it is now the stated one.

Two smaller findings, both prompt fixes rather than code: the hour committed as
`Vrusha Hourly Builder` because a fresh sandbox has no git identity, and it bundled
a `vrusha/doctor.py` fix into a commit that claimed to be about the goal. The
`doctor` fix itself was correct — `tokenizers` is an optional extra whose own
consequence line says the pure-python BPE is a working fallback — but a commit that
mixes concerns cannot be reverted without losing the good part.

---

## Part 7 — What would make this plan wrong

Stated up front, because a plan with no falsifier is a wish.

1. **The hour is too short for training.** If a 35M step takes longer than the
   hour, M5 fails and the answer is checkpoint-and-resume, not a bigger lease.
2. **The corpus is too thin.** If 10k chunks do not beat the extractive baseline,
   the model is not the bottleneck and M1 is where the effort goes.
3. **The 8M preset cannot compose.** If int8 8M answers worse than retrieval
   alone, ship retrieval alone and call the model an optional extra. That is a
   valid product, not a failure.
4. **Drive is not a filesystem.** No code reads Drive as if it were a disk. If a
   script needs a file, the file is in git or it is fetched explicitly.

---

## Part 8 — The first five tasks, exactly as they go into the queue

```bash
python -m brain task add --slug m0-set-goal --title "Record the goal in meta" --priority 100
python -m brain task add --slug m0-first-cycle --title "Run one cycle end to end and commit the snapshot" --priority 95
python -m brain task add --slug m1-ingest-10k --title "Ingest 10k chunks, prove refs de-duplication" --priority 80
python -m brain task add --slug m2-tokenizer --title "Train the 8192 BPE and prove round-trip" --priority 70
python -m brain task add --slug m3-dataset --title "Shards plus a seeded held-out split" --priority 60
```

The loop picks `m0-set-goal` first because priority is 100, and after that the
order is the milestone order. A new task added at priority 90 jumps the queue,
which is what "urgent" means.
