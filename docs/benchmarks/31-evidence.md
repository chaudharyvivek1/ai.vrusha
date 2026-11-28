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
