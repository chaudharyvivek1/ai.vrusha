# Writing a PDF

**Benchmark:** `pdf` · **measures:** writing a PDF, and whether it opens · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `write_ms` | 2.41 |
| `pages` | 10 |
| **`opened_pages`** | **10** |
| `kb` | 8.5 |

## What each number is

Ten pages, each with a heading, body text and a 2x2 table: **2.41 ms and 8.5 KB**, with
no library involved.

`opened_pages` is the number that matters: the benchmark opens the file with PyMuPDF and
records how many pages it found. **A PDF that writes but does not open reads as 0, not
as a fast number.**

## What it does not measure

Visual fidelity, font embedding, or anything outside WinAnsi -- `₹` and Devanagari
become `?` because embedding a font is the dependency the core rule forbids.
