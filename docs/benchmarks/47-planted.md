# Planted facts through compaction

**Benchmark:** `planted` · **measures:** a decision through compaction, and a caught loss · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| `cases` | 5 |
| `compacted` | 5 |
| **`kept`** | **5** |
| **`verified`** | **5** |
| **`caught_a_loss`** | **5** |
| `ms` | 0.77 |

## The half that matters

A verifier that never fails is not a verifier. Each case is measured twice: as compaction
produces it, and with **the probe deliberately replaced by `nothing`**. Every corruption was
rejected -- **5 of 5**.

## Why this number is worth quoting and the safety 1.00 was not

| | safety (wave 103) | compaction (wave 106) |
|---|---|---|
| the negative test | none | **a corrupted summary** |
| what a broken implementation scores | **1.00** (flags everything) | **0 / 5** |

**The safety set could be passed by a detector that flags everything. This one cannot be
passed by a verifier that always says ok**, because half the measurement is a summary that
must be rejected.

## The measurement bug found first

The first version used the fact's **first word** as its probe -- `the` for two cases -- so
`kept` was true for reasons unrelated to the fact. It read 5/5 and meant nothing. Fixed
with a distinctive probe per case and a test that each appears in exactly one summary.

## What this does not measure

A summary that drops a fact **and still verifies** - a fact reworded rather than removed -
a real HaluEval set (not downloadable here) - runs longer than 12 entries.
