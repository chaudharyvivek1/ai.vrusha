# Redaction

**Benchmark:** `redact` · **measures:** replacing named entities, and what leaks · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `names` | 20 |
| `mentions` | 500 |
| `redact_ms` | 22.40 |
| `replaced` | 500 |
| **`leaked_in_pdf`** | **0** |

## What each number is

500 mentions of 20 names in **22.4 ms**.

`leaked_in_pdf` is the number that matters: the benchmark redacts a document, **writes
a PDF**, and counts how many of the 20 names survive in the raw bytes. **A redactor that
scores 500 replaced and 3 leaked would be worse than useless**, and this is the number
that says so.

## Why longest-first is not a detail

Replacing `Tata` before `Tata Consultancy Services` leaves `[REDACTED] Consultancy
Services` — which still identifies the company. The names are sorted by length so the
most specific wins.

## What it does not measure

Redacting an **existing** PDF's text layer (this writes documents rather than editing
them), or redacting an image (OCR is a seam with no binary here).
