# Merging findings

**Benchmark:** `evidence` · **measures:** merging findings, and what it saves · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `findings` | 60 |
| `facts` | 12 |
| `merged` | 48 |
| `merge_ms` | 0.43 |
| `render_ms` | 0.10 |
| `brief_chars` | 628 |
| `conflict_ms` | 0.87 |

## What each number is

60 findings, of which 48 were duplicates of one already seen. **They became 12 facts —
an 80% reduction — in 0.43 ms**, and the rendered brief is **628 characters**.

A later stage reads 628 characters instead of 60 overlapping paragraphs, and every
line carries the seqs that support it.

## The rule: identity, not similarity

Two findings merge only when identical after normalisation. `revenue of 100` and
`revenue of 200` stay two facts — a test pins that pair. A re-worded duplicate
survives as two facts, which is the safe failure: a reader sees the same thing twice
rather than two things as one.


## Conflict detection

Two rules, both narrow: **disjoint numbers** for one subject (`revenue of 100` against
`revenue of 200`) and **a negation on one side only**. It costs **0.87 ms** for 12
facts — affordable on every brief.

**It reports; it does not resolve.** Both facts survive and neither is marked wrong.
Choosing which source to believe is a policy nobody has written, and a wrong automatic
choice is worse than a visible one.

Two bugs found while building it, both in the subject key: a date added a number and
was read as a contradiction, and the negation word itself split the subject so the
conflict was never compared. **The feature's own trigger words leaking into the key
that decides whether to compare.**
