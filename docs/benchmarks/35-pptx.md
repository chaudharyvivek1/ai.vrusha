# Building a deck

**Benchmark:** `pptx` · **measures:** building a deck, and whether it opens · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `write_ms` | 51.05 |
| `slides` | 20 |
| **`opens`** | **1** |

## What each number is

20 slides, each with four bullets and a 2x2 table: **51 ms to write**.

`opens` is the number that matters: the benchmark converts the deck with LibreOffice
and records whether a PDF came out. **A deck that writes but does not open is a
benchmark failure, not a fast number** -- and two bugs in this part (invisible text, and
an off-by-one that made slide 1 show slide 2) were invisible to every check that did
not open the file.

## What it does not measure

Visual fidelity: the deck is minimal by design (no images, no animations, bullets are
`•`-prefixed text rather than DrawingML paragraph properties).
