# The week — architecture for 168 unattended hours

**Written 2026-12-23.** The loop has run six hours and produced six cycles, six
closed tasks, one real result (the indexed BPE trainer) and one structural problem:
the queue grew faster than it drained. This document is the architecture for the
week that follows, and it ends with a number you can check on 2026-12-30.

---

## 1. The three clocks

| clock | period | who | what it decides |
|---|---|---|---|
| **hour** | 60 min | the six lanes | one task, one measurement, one note |
| **day** | 24 h | consolidator | the recovery point, the shard check, the day's numbers |
| **week** | 7 d | you | whether the thing is worth continuing |

The loop only ever optimises the hour. The day exists so a week can be read. The
week exists so the hour can be judged by someone who was not in it.

---

## 2. The hour, as a budget

| lane | slot | budget | writes |
|---|---|---|---|
| builder | `:00` | **55 min** | the branch, the store |
| researcher | `:05` | 10 min | one note |
| verifier | `:10` | 10 min | one note |
| reviewer | `:15` | 10 min | one note |
| master | `:55` | 5 min | one plan note |
| consolidator | `23:10` | 20 min | `05-db/`, one note |

168 hours a week × 1 task = **168 task-hours available**. The plan is 49 hours of
work. The plan is not the constraint. **The constraint is that the loop spends its
hours on itself**, and six hours of evidence says it does: of six cycles, four were
M0 infrastructure the loop built for itself.

That is not waste — a loop that cannot guard its own hour cannot be trusted for a
week — but it has to stop, and §3 is where it stops.

---

## 3. The divergence fix — three mechanisms

Measured over six hours: readers added **~2.3 tasks/hour**, the builder closed
**1.0**. Net +1.3 an hour, ~31 a day, ~215 a week. Without a fix, the builder spends
week one on an ever-growing list of small corrections and never reaches the model.

### 3.1 A bounded working set

`queue.WIP_CAP = 12`. A new task lands in `pending` while there is room and in
`backlog` when there is not. `cycle.begin` promotes from the backlog in priority
order, so the working set refills every hour and the backlog is a waiting room, not
a graveyard.

**Why 12.** One builder closes about one task an hour. Twelve is a day's work in
flight — enough that an hour never starts empty, small enough that the list is a
plan and not an aspiration.

### 3.2 A priority ceiling on self-generated work

This is the part that actually fixes it. **A finding the loop made about itself
does not outrank the model.**

| tier | priority | what |
|---|---|---|
| critical path | **60–100** | M1–M9: corpus, tokenizer, dataset, train, quantise, answer, refuse, serve |
| enabling | **30–59** | a fix without which a critical-path task cannot start |
| housekeeping | **0–29** | label errors, duplicate folders, a note that miscounted |

A reader's finding enters at **≤ 40** unless it blocks a critical-path task, in
which case it enters as `enabling` and says which task it unblocks. A finding with
no blocking relationship is housekeeping by definition.

**The rule in one sentence: the backlog may grow, the critical path may not wait.**

### 3.3 `blocked` is a decision owed, not a parking space

The handoff now prints every blocked task with its reason under *"Blocked — decide
one of these this hour"*. The builder must escalate it with a different way, fail it
with the list of what it ruled out, or write a note saying why it waits. Two
blocked tasks were already sitting there; a week of that would be a fortnight of
silence.

---

## 4. The dead-end register, and why it now works

`approaches` records every way a task was tried and what killed it. `escalate`
records the dead end, names the next way, and returns the task to the queue.

**It was broken for its first six hours** — the table existed, but `export.py` never
wrote it, so the register lived only in a gitignored database and died with every
sandbox. It is now in `snapshot.json`'s counts, in `approaches.json`, in the import
path, and in the drop guard. A week of dead ends is only worth having if the week
after can read them.

---

## 5. What breaks in 168 hours, and the detector for each

| failure | how it shows | detector |
|---|---|---|
| the queue diverges | backlog grows, nothing on the critical path closes | `brain status` — backlog vs pending |
| a task loops on one approach | `attempts` rises, notes do not | reviewer's carried-over check |
| the snapshot shrinks | a table loses rows | `SnapshotShrinks` refuses the export |
| an hour is claimed twice | two cycles with the same work | `brain guard` |
| the mirror goes stale | Drive disagrees with the branch | `snapshot.json` counts vs `brain status` |
| a reader writes into a duplicate folder | two `03-notes` | consolidator's shard check |
| the suite goes red | builder refuses to commit | verifier's independent run |
| a lane stops silently | no note for its slot | master's plan note says `deferred` |

**The one failure with no detector is the one that matters:** an hour that reports
success and did nothing. The verifier exists for that, and it must never be cut.

---

## 6. The result, on 2026-12-30

Not "it works". A number, checkable, with an interval:

| # | deliverable | how it is checked |
|---|---|---|
| 1 | **`tiny` preset trained** on a real corpus, 8M params, CPU | a checkpoint on `05-db/` or `07-artifacts/`, and a loss curve with step numbers |
| 2 | **answer accuracy** on the 1,259 prose and 400 identifier sets | a 95% interval, against the extractive baseline of **0.149 / 0.168** |
| 3 | **refusal rate** | ≥ 90% on unanswerable, ≤ 10% on answerable |
| 4 | **cost** | tokens/second and peak RSS on 2 cores, int8 |
| 5 | **the loop survived** | 168 cycles attempted, `failed` count, and the hours with no note |

**The honest expectation, stated in advance so it can be wrong:** items 1 and 4 are
likely; item 2 is a coin-flip; item 3 is likely if the refusal test set is written
early. If item 2 fails, the finding is that a 8M model does not beat extractive
retrieval at this corpus size — which is a real, publishable answer, and it moves
the plan to the 35M preset rather than ending it.

---

## 7. Your hour, after the week

Read three files, in this order, and you are current in ten minutes:

1. `03-notes/day-2026-12-30.md` — the consolidator's summary of the day
2. `06-metrics/ledger.csv` — every number with its `n` and interval
3. `01-handoff/HANDOFF.md` — where it is and what it will do next

Then decide one of three things:

- **continue** — say nothing, the loop continues
- **redirect** — change one line in `meta.goal`, and every later hour follows it
- **stop** — delete or pause the six crons; nothing is lost, the branch holds it all

---

## 8. What does not scale past a week

Said now, so it is not a surprise on day 8:

- **One builder is one task an hour.** 168 tasks a week is the ceiling, whatever the
  number of readers. More throughput needs a second builder on a second branch.
- **`02-cycles/` gains 168 files a week**, ~8,760 a year. The shard trigger is 720
  files; it fires in week five.
- **The backlog is bounded, the archive is not.** Housekeeping accumulates in
  `backlog` forever. A monthly pass that fails or closes the bottom of the backlog
  is the answer, and it is not built yet.
- **The master lane cannot edit crons.** It has run four times and applied zero
  prompts, because the scheduled agent has no cron tool. Its plan note is advisory
  until a person acts on it — that is the honest state, and pretending otherwise
  wastes an hour a day.
