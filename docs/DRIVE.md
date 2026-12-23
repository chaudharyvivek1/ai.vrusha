# The Drive contract — one folder, nine rooms, nothing that can drift

**Written 2026-12-23, cycle 2.** This is the rulebook for `VrushaBrain/`: who
writes each folder, how often, what a name looks like, how big it is allowed to
get, and what must never be put there. `docs/DRIVE-SYNC.md` covers the older
`vrusha-data` export; this file covers the folder the hourly loop actually writes.

The folder's own `00-READ-ME-FIRST.md` is the reader's view. This is the
**writer's** contract, and it exists because a folder two writers touch without
rules becomes a folder nobody can trust.

---

## 1. The one-way rule, and why it is not a preference

```
   git (branch ai-dev)  --->  VrushaBrain/  --->  a person, on a phone
        the truth              the mirror            the reader
```

**Git is the truth. Drive is the mirror. Never the reverse.**

| property | git | Drive |
|---|---|---|
| transactions | yes, one atomic commit | no |
| diff and revert | yes | no |
| merge two writers | yes | no — last write wins, silently |
| readable on a phone | awkward | yes |
| readable by the next hour | **yes** | not relied on |

Drive has no transactions, no diff and no merge. Two hours that disagree cannot
be reconciled there, and **a fact that exists only on Drive is not state**: the
next hour clones a branch, and if the fact is not in the branch, the fact does
not exist for the loop.

So the folder is written **at the end of an hour, in one direction, from what was
already committed**. An hour that dies before the commit leaves the folder one
hour stale, and stale-by-one-hour is the designed failure — visible, bounded,
self-healing on the next run.

---

## 2. The nine rooms, and who owns each

Numbered, because the numbers are the reading order and a reader should not have
to guess.

| # | folder | written by | cadence | overwrite? |
|---|---|---|---|---|
| — | `00-READ-ME-FIRST.md` | a person | when the design changes | yes, deliberately |
| 01 | `01-handoff/` | **builder only** | every hour | **yes** — it is a view of `brain/state/HANDOFF.md` |
| 02 | `02-cycles/` | **builder only** | one new file per hour | **never** |
| 03 | `03-notes/` | builder, and one file each from reviewer / researcher / verifier / master | hourly | **never** |
| 04 | `04-state/` | **builder only** | every hour | **yes** — the six JSON files are the current state |
| 05 | `05-db/` | **consolidator only** | once a day | yes, that day's file |
| 06 | `06-metrics/` | **builder only** | append-only | **never** — append |
| 07 | `07-artifacts/` | **builder only** | when a big file is produced | **never** — keyed by hash |
| 08 | `08-archive/` | **builder only** | when something is superseded | **never** |
| 09 | `09-inbox/` | **a person** | whenever you have data | the loop consumes and archives |

**The readers share `03-notes/` and never collide, because the filename carries the
lane.** Four lanes, four prefixes, one UTC timestamp each:

```
03-notes/review-2026-12-23T06-15.md      reviewer
03-notes/research-2026-12-23T06-30.md    researcher
03-notes/verify-2026-12-23T06-45.md      verifier
03-notes/plan-2026-12-23T06-55.md        master
```

A lane that runs twice writes a *second* file rather than replacing the first.
That is the only reason four readers may share one room: no two of them can ever
produce the same name. `docs/LANES.md` is the full contract.

**Eight of the nine are the loop's. `09-inbox/` is yours**, and it is the only
folder you write. That asymmetry is the point: there is exactly one way for a
human to put something in, and it cannot collide with anything the loop does.

---

## 3. `09-inbox/` — how you give the system data

Drop files here and say what they are. The next hour picks them up, ingests them
through `vrusha ingest`, and moves the originals to `08-archive/` with the ingest
manifest that recorded them.

```
09-inbox/
  2026-12-23-corpus-hindi-wiki/
     README.md        <- required: what this is, where it came from, the licence
     *.txt / *.md / *.json / *.csv
```

**The `README.md` is not optional.** Ingest refuses a corpus with an `unknown`
licence rather than guessing (`--licence` is explicit for exactly this reason), so
a drop with no licence line is a drop that gets refused and a note that says why.
One line is enough: `licence: CC-BY-SA-4.0, source: hi.wikipedia.org dump
2026-12-01`.

**One folder per drop, dated, never two drops in one folder.** The folder name
becomes the ingest's name, and a name that is a date is a name that sorts.

**Nothing is ingested from `09-inbox/` automatically by a background process.** An
hour reads it, and an hour is a thing you can read the log of.

---

## 4. Naming, exactly

| folder | name | example |
|---|---|---|
| 02-cycles | `YYYY-MM-DDTHH-MM.md`, **UTC** | `2026-12-23T05-16.md` |
| 03-notes | `<slug>.md`, stable, lower-case, hyphens | `sub-agents-are-read-only.md` |
| 04-state | the six names, unchanged | `state.json`, `tasks.json`, … |
| 05-db | `brain-YYYY-MM-DD.db` | `brain-2026-12-23.db` |
| 06-metrics | `ledger.csv`, one file | `ledger.csv` |
| 07-artifacts | `<first-16-of-sha256>/<original-name>` | `9f2c0a7b1d4e5f60/model-8m-int8.bin` |
| 08-archive | `<original-path>-<YYYY-MM-DD>` | `2026-11-30-run/` → `2026-11-30-run-2026-12-23/` |

**UTC everywhere.** The loop runs hourly across whatever timezone the reader is
in, and a log named in local time is a log that repeats an hour twice a year.

**No spaces, no capitals, no `final`, no `v2`.** A version belongs inside the file
or in git history, never in the name — `MASTER-PLAN-V6.md` is the one deliberate
exception, and it is a document with a published successor, not a state file.

**`07-artifacts/` is keyed by hash prefix, not by date**, because the same bytes
produced twice must be one file. That is the same rule as `blobs.sha256` in the
store, applied to the mirror.

---

## 5. How it scales, with the arithmetic

The loop writes roughly this much per day:

| what | per hour | per day | per year |
|---|---|---|---|
| `02-cycles/` (≈4 KB each) | 1 file | 24 files, 96 KB | **8,760 files, 35 MB** |
| `04-state/` (overwritten) | — | ~40 KB steady | 40 KB |
| `06-metrics/ledger.csv` (append) | ~5 rows | ~120 rows | 44k rows, ~4 MB |
| `05-db/` (daily) | — | 86 KB, growing | 31 MB + growth |
| `07-artifacts/` | — | checkpoints only | **the only real number** |

**Total text is under 100 MB a year. The artifacts are the whole question**, and
that is why a checkpoint is keyed by hash and a corpus is never mirrored: 15 GB of
free Drive would otherwise be three training runs.

### The three sharding triggers

Written down now so that nobody has to invent a rule at 3 a.m.:

| trigger | what happens |
|---|---|
| `02-cycles/` passes **720 files** (one month) | move the finished month into `02-cycles/2026-12/`, keep the current month flat |
| `ledger.csv` passes **50,000 rows** (about a year) | rotate to `ledger-2026.csv`, start `ledger.csv` fresh, keep both |
| `07-artifacts/` passes **10 GB** | move checkpoints older than the newest two per preset into `08-archive/artifacts/` |

**Each trigger keeps the newest thing at the flat, obvious path.** A reader who
opens the folder should never have to search for this hour.

---

## 6. What never goes in this folder

| never | why |
|---|---|
| **secrets** — tokens, `.env`, API keys, service-account JSON | a shared Drive link is one mis-click from public |
| **personal documents** | this folder is about a model, not a person; keep identity documents out of it entirely |
| **source code** | git holds it, with history; a zip of code on Drive is a second copy that is wrong by tomorrow |
| **a database, except `05-db/`** | a committed or mirrored database is a mirrored corpus, with every licence attached |
| **anything a person edited by hand** | an edited state file is a state file that disagrees with the branch, and the branch wins, so the edit is lost silently |
| **a fact that exists only here** | the next hour cannot see it, so it is not state |

**The `04-state/` edit is the dangerous one**, because it looks like it would
work. It does not: the next hour imports `brain/state/` from the branch, and a
hand-edit on Drive is overwritten without a warning.

---

## 7. What an hour does, in the folder, in order

```
   ...work committed and pushed to ai-dev...
        |
   01-handoff/HANDOFF.md      overwrite   <- from `python -m brain export`
   04-state/*.json            overwrite   <- the six files + snapshot.json
   02-cycles/<utc>.md         create      <- what was claimed, changed, verified
   06-metrics/ledger.csv      append      <- the new rows only
   03-notes/<doc>.md          overwrite   <- any docs/*.md changed this hour
   09-inbox/<drop>/           consume     <- ingest, then move to 08-archive
   05-db/brain-<date>.db      once a day  <- not every hour
```

**The `03-notes/` line was missing for the first seven hours**, and the effect was
exactly what you would expect: the live state on Drive was current to the minute
while `PLAN-V7.md`, `SCOPE.md` and the lane contract were absent entirely. A mirror
that covers the state but not the plan is a mirror that shows what happened and not
what was decided. Any `docs/*.md` touched in the hour is copied up by name.

**The order is the order of value.** If the hour dies halfway, the handoff is
already right, the state is already right, and the cycle log is missing — which is
the cheapest of the three to lose, because the next hour's handoff summarises it.

**Never delete, never overwrite `02`, `03`, `06`, `07`, `08`.** Every one of those
is a record of something that happened, and the system's whole claim is that a
later hour cannot tell "never known" from "removed" — so it never removes.

---

## 8. The check that keeps the mirror honest

```bash
python -m brain export --dir brain/state     # then compare, do not assume
python -m brain mirror check                 # exits 1 when the folder is behind
python -m brain mirror mark --cycle <n>      # after a mirror that succeeded
```

**The store records the mirror, because it cannot read Drive.** `mirror mark` writes
`meta.mirrored_cycle`; `mirror check` compares it against the latest cycle and exits
1 when they disagree. That makes a stale folder visible **from the branch**, without
the next hour touching Drive at all.

**The mirror is part of the definition of done.** A cycle whose upload failed is not
a finished cycle: it ends `failed` with the error, because a `done` cycle that did
not reach the folder is a cycle the reader cannot see.

`snapshot.json` carries a row count per table and a sha256 per file. After the
mirror, the counts in `04-state/snapshot.json` must equal what
`python -m brain status` prints, and the files copied must be the files the
manifest hashed.

**A mirror that is meant to be current is worse than one that never claimed to be**
— that is the lesson `docs/DRIVE-SYNC.md` records from sixty waves of a README
that said "249 tests" while the suite said otherwise. The manifest is what turns a
stale mirror into a visible one.
