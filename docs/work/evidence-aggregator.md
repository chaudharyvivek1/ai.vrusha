# A cross-stage evidence aggregator

**Wave 74 · `vrusha/store/evidence.py`, `vrusha/compare.py`, `bench/registry.py`**

## What was missing

A staged run leaves findings on the board, one per task, and the next stage reads
them with `board.since(...)`. That works while there are three. At thirty it is a
wall of overlapping text with no way to tell which task said what, and **the same
fact repeated by two tasks looks like two facts.**

Three functions close that gap:

- **`gather`** — every finding for a run, in order, with provenance
- **`merge`** — identical findings collapse to one, and the one keeps *every* source
- **`render`** — a compact brief, one line per fact, with the seqs that support it

## The benchmark

```
findings=60  facts=12  merged=48  merge_ms=0.43  render_ms=0.10  brief_chars=628
```

**60 findings became 12 facts — an 80% reduction** — in **0.43 ms**, and the brief is
**628 characters**. That is the whole point: a later stage reads 628 characters
instead of 60 overlapping paragraphs, and every line says where it came from.

## The rule is identity, not similarity

Two findings merge **only when their text is identical after normalisation** —
lower-cased, punctuation and whitespace removed. Not similarity, not a ratio.

```
"Infosys reported revenue of 100."  and  "Infosys reported revenue of 200."
  -> two facts, not one
```

A similarity merge would silently combine two different facts about two different
companies, and the point of the board is that a claim can be traced. A test pins this
exact pair.

**The trade-off, stated:** a re-worded duplicate survives as two facts. That is the
safe failure — a reader sees the same thing twice rather than two things as one.

## Wired into the compare step

`compare.multistep` now hands the compare task `evidence.render(aggregate(...))`
instead of the raw findings, so the measured context (921 characters before) is now a
merged brief with provenance.

## Errors found and fixed

**None.** The module is new and the fourteen tests passed first time — which is worth
recording, because it is rare in this project and it happened on the wave where the
design rule (identity, not similarity) was written down *before* the code.

## What it does not do

| limitation | why |
|---|---|
| semantic deduplication | identity only, by choice |
| conflict detection | two contradictory facts both survive, unflagged |
| ranking evidence | first-seen order, no weighting |
| cross-run aggregation | one run at a time |

## Checklist

- [x] identical findings collapse, near misses do not (tested, both directions)
- [x] every source survives the merge (tested)
- [x] first-seen order, first spelling kept (tested)
- [x] empty and blank findings dropped (tested)
- [x] benchmarked: 80% reduction in 0.43 ms
- [x] wired into the compare step
- [ ] conflict detection
