# Part 11 — OCR on a scanned page

**Wave 83 · `vrusha/docs/scan.py`, `bench/registry.py`, `tests/test_scan.py`**
**Phase 1 (documents), part 6 of 8**

## The acceptance clause is about the message

> *a scanned page yields text; **without the extra installed, the command says what to
> install***

The second half is the one that can be tested on this machine, because **Tesseract is
not installed and cannot be** — no root, no binary. So the deliverable is:

```
this page is a scan and OCR is not installed; install it with
`pip install vrusha[ocr]` and the `tesseract` binary
(Debian: apt-get install tesseract-ocr)
```

**That string is tested**, not a docstring. A `RuntimeError` saying "tesseract not
found" tells a user nothing about what to do next.

## Two things, only one needs a binary

| | needs | measured |
|---|---|---|
| **finding** a scanned page | nothing — text length and image count | **19.86 ms for 10 pages** |
| **reading** one | Tesseract | **not available here** |

A page with images and **no** text is a scan. A page with images **and** text is a
normal page with a logo, and OCR'ing it would cost seconds to produce what the text
layer already has. That distinction is tested in both directions.

## The benchmark

```
detect_ms=19.86  pages=10  scanned=10  ocr_available=0
```

Ten image-only pages, detected in **19.86 ms** — about 2 ms a page, which is affordable
on an ingest path.

`ocr_available=0` is recorded rather than hidden: a benchmark that says "10 scanned
pages" without saying whether anything could read them would be the same trap as
`model2vec` reading 0.475.

## What is honest about this part

**The reading path is tested with a fake engine, not with Tesseract.** The seam is real
(`store/ocr.py` from wave 61), the wiring is real (`read_page` renders the page at 200
DPI and hands the PNG to the engine), and the actual OCR quality is **unknown**.

That is the same position as Parts 16, 36 and 37, and it is stated rather than papered
over: three parts in this project are seams waiting for a binary.

## Errors found and fixed

**One, in my own API:** `Page.chars` was used by the test and did not exist — the
`scanned` property computed `len(self.text.strip())` inline instead. Fixed by adding
the property and using it in all three places, so the definition of "how much text"
lives in one spot.

## What this does not do

| limitation | why |
|---|---|
| read a scan | no Tesseract here |
| detect a rotated or partial scan | the rule is text length and image count |
| multi-column layout reconstruction | OCR output is linear text |
| language selection | the engine's `language` attribute, not exposed here |

## Checklist

- [x] a text page is not a scan (tested)
- [x] an image-only page **is** a scan (tested)
- [x] a page with images **and** text is not a scan (tested)
- [x] a text page is never sent to OCR (tested)
- [x] **the missing-extra message names the package and the binary** (tested)
- [x] a page is read when an engine exists (tested with a fake)
- [x] a page number outside the document is refused (tested)
- [x] benchmarked: 19.86 ms for 10 pages, `ocr_available` recorded
- [ ] Part 12: spreadsheet formulas as data
