# The brain: durable state for an agent that forgets every hour

An hourly run starts with no conversation, no variables and no memory. Everything
it needs has to be on disk and in git, in a shape that survives a fresh sandbox.
That is `brain/`.

```bash
python -m brain status      # where we are
python -m brain handoff     # what the next hour needs, as markdown
python -m brain next        # what would be claimed
python -m brain claim --agent hour-05
python -m brain done --slug m0-first-cycle --summary "committed the snapshot"
python -m brain export --dir brain/state
```

---

## 1. The five properties, and where each is enforced

| property | enforced by | the test |
|---|---|---|
| no data is ever hard-deleted | `deleted_at` on every record table; no delete function exists | `test_a_deleted_row_still_exists` |
| the same bytes are stored once | `blobs.sha256` is the primary key | `test_identical_bytes_are_stored_once` |
| an address is never re-pointed | `db.put_address` raises `AddressConflict` | `test_an_address_pointed_at_different_bytes_raises` |
| a dead hour cannot hold a task | `queue.claim` expires leases | `test_an_expired_lease_is_released_to_the_next_hour` |
| every number carries its interval | `metrics.n`, `ci_low`, `ci_high` are columns | `test_a_metric_needs_both_interval_ends` |

A property with no test is a comment, so each one has one.

---

## 2. The hour, in order

```
   git pull ai-dev                     the code and the committed state
        |
   python -m brain handoff             what the last hours learned
        |
   python -m brain claim --agent …     one task, leased for the hour
        |
   … the work …                        tests run before anything is committed
        |
   python -m brain done --slug …       the result, recorded
   python -m brain note add …          what the next hour needs to know
   python -m brain metric add …        any number, with its n and its interval
        |
   python -m brain export --dir …      JSON snapshot + HANDOFF.md
        |
   git commit && git push ai-dev       the state survives the sandbox
        |
   copy the snapshot to Drive          the mirror a person reads
```

**The lease is the whole trick.** A claim is a timestamp, not a flag. If the hour
dies, the lease expires and the next hour takes the task back with `attempts`
already at 2 — so a task that keeps dying is visible instead of looking untouched.

---

## 3. The two databases, and which one is called first

```
   agent / sub-agent
        |
        v
   JSON server   python -m brain serve --port 8788      <-- called first
        |        GET /state /handoff /tasks /notes /metrics
        |        POST /claim /complete /task /note /metric
        v
   SQLite        brain/state/brain.db                   <-- the permanent store
```

The JSON layer is the read path and the place relations are computed. It never
holds a fact of its own: every route is a query, and the answer can be rebuilt
from the database. Put the queue in JSON and you lose atomic claims; put derived
relations in SQLite and you store the same fact twice and let the copies drift.

It binds to `127.0.0.1` by default, because it has no authentication and the right
default for a store with no password is *not reachable*.

---

## 4. What is committed, and what is not

| file | in git | on Drive | why |
|---|---|---|---|
| `brain/state/*.json` | **yes** | **yes** | small, diffable, readable without SQLite |
| `brain/state/HANDOFF.md` | **yes** | **yes** | the file the next hour reads first |
| `brain/state/brain.db` | no — `*.db` is ignored | **yes** | a committed database is a committed corpus that grows history forever |
| `model/checkpoints/*` | no | **yes** | gigabytes, and a checkpoint is reproducible from a seed |
| corpus and chunks | no | **yes** | licence of every stored document travels with it |

This is the rule already in `docs/DRIVE-SYNC.md`, applied to the brain: **the
database is built, not committed.**

---

## 5. The Drive folder — `VrushaBrain`

One folder, numbered so it sorts, and every folder has a file in it because an
empty folder is a question the reader has to ask.

```
VrushaBrain/
├── 00-READ-ME-FIRST.md          what this is, and the order to read it in
├── 01-handoff/                  HANDOFF.md — always the latest hour, overwritten
├── 02-cycles/                   one file per hour: 2026-12-23T05-00.md
├── 03-notes/                    decisions, findings, research — never overwritten
├── 04-state/                    the JSON snapshot: state, tasks, notes, metrics
├── 05-db/                       brain.db and the built vrusha.db (vacuumed)
├── 06-metrics/                  the benchmark ledger, one row per measurement
├── 07-artifacts/                content-addressed files, by sha256 prefix
└── 08-archive/                  superseded snapshots and soft-deleted records
```

### How to use it

**If you are a person:** read `00-READ-ME-FIRST.md`, then `01-handoff/HANDOFF.md`.
That one file says what the last hours did, what is next and every number with its
interval. Nothing else is required reading.

**If you are the hourly agent:** you do not read Drive. You clone `ai-dev`, run
`python -m brain handoff`, and work. Drive is written at the end of the hour as a
mirror. **A file that exists only on Drive is not state** — Drive has no
transactions, no diff and no merge, so it cannot be the thing two hours agree on.

**If you want to check something:** `06-metrics/` is append-only and each row
carries `n`, `ci_low`, `ci_high`. A row without an interval was written by
something that skipped the constraint.

**If you want to undo something:** `08-archive/` holds it. Nothing is deleted
anywhere in this system — not in the store, not on Drive.

### Why numbered prefixes

`01-handoff` sorts before `02-cycles` in every file browser and every shell glob.
The number is the reading order, and the reading order is the design.

### Why `01-handoff` is overwritten and `02-cycles` is not

`HANDOFF.md` answers "where are we now" and a stale answer is worse than none.
`02-cycles/` answers "what happened in hour 41" and that answer never changes. One
file is a view; the other is a record.

---

## 6. Growing it without it becoming a mess

Four rules, and they are enough:

1. **One folder, one writer.** `01-handoff` and `04-state` are written by the
   hourly loop only. `03-notes` is written by anyone. `05-db` by the export step.
   Two writers in one folder is how a folder starts to disagree with itself.
2. **Nothing is deleted, only moved.** A superseded snapshot goes to
   `08-archive/` with its date in the name. Drive has no undo worth relying on.
3. **A new top-level folder needs a number and a reason.** If it does not fit one
   of the eight, it goes in `03-notes` with a date prefix.
4. **Every folder has a file in it.** An empty folder looks like a missing step.

---

## 7. The commands, in full

```bash
# the hour
python -m brain handoff
python -m brain claim --agent hour-05 --lease 3600
python -m brain done --slug m2-tokenizer --summary "vocab 8192, round-trip exact"
python -m brain fail --slug m2-tokenizer --error "tokenizers not installed"
python -m brain release --slug m2-tokenizer --reason "ran out of the hour"

# the queue
python -m brain task add --slug x --title "…" --priority 80
python -m brain task list --state pending
python -m brain next

# what was learned
python -m brain note add --title "Byte-level BPE" --body "vocab 8192, no UNK"
python -m brain metric add --name answer --value 0.149 --n 1259 --ci-low 0.13 --ci-high 0.17
python -m brain event add --kind finding --subject pricing --body '{"rows": 6}'

# storage
python -m brain blob put --file doc.txt --kind document
python -m brain addr put --addr doc:12 --file doc.txt --label "pricing page"
python -m brain addr get --addr doc:12

# the read path
python -m brain serve --port 8788
python -m brain export --dir brain/state
```

`python -m brain --help` lists them all; there is no command that deletes.
