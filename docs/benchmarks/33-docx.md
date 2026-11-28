# Reading and writing a .docx

**Benchmark:** `docx` · **measures:** reading and writing a .docx · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `write_ms` | 1.07 |
| `read_ms` | 3.78 |
| `paragraphs` | 80 |
| `cells` | 40 |

## What each number is

An 80-paragraph document with a 10x4 table, written and read on the standard library
alone — no `python-docx`, so the core gains no dependency.

Reading is slower than writing because it parses XML. Both are far below any retrieval
cost (10.66 ms), so a document can be read on the ingest path without thought.

## What it does not measure

Fidelity on real-world documents: images, footnotes, numbering and custom styles are
dropped by design and reported in `Document.dropped`.
