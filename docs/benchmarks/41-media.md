# Storing images as chunks

**Benchmark:** `media` · **measures:** storing images as chunks · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `images` | 250 |
| `write_ms` | 33.15 |
| `per_image_us` | 662.99 |
| `captioned` | 250 |

## What each number is

250 images written as `kind='image'` chunks in **33 ms** -- **663 us each**. Slower than
a prose chunk because every write commits, and still far below any fetch, so an ingest
path can afford it.

`captioned=250` means every chunk's text carries a real caption rather than falling back
to its source.

## What this does not measure

Whether the pixels say anything: this module stores **metadata**, not vision. An image is
findable by its caption and source, and `store/ocr.py` is the seam for reading it -- one
that declines by default because Tesseract is not installed here.
