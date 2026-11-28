# Finding scanned pages

**Benchmark:** `scan` · **measures:** finding scanned pages, which must be free · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `detect_ms` | 19.86 |
| `pages` | 10 |
| `scanned` | 10 |
| `ocr_available` | 0 |

## What each number is

Ten image-only pages, detected in **19.86 ms** -- about 2 ms a page, affordable on an
ingest path. Detection needs no binary: a page with images and no extractable text is a
scan.

`ocr_available=0` is recorded rather than hidden. A benchmark reporting "10 scanned
pages" without saying whether anything could read them would be the same trap as
`model2vec` reading 0.475.

## What is NOT measured

**Reading a scan.** Tesseract is not installed and cannot be on this machine (no root),
so the reading path is tested with a fake engine. The wiring is real -- the page is
rendered at 200 DPI and the PNG handed to the engine -- and the OCR quality is
**unknown**.
