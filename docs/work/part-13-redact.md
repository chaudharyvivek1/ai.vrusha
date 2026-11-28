# Part 13 — redaction, and Phase 1 closed

**Wave 85 · `vrusha/docs/redact.py`, `bench/registry.py`, `tests/test_redact.py`**
**Phase 1 (documents), part 8 of 8**

## Three rules, and the first is what makes it redaction

**Longest name first.** `Tata Consultancy Services` is replaced before `Tata`, or the
result is `[REDACTED] Consultancy Services` — **which still identifies the company.**

```
Tata Consultancy Services beat Infosys. Tata Steel rose. Tatasky is unrelated.
  ->  [REDACTED] beat [REDACTED]. [REDACTED] Steel rose. Tatasky is unrelated.
      3 replacement(s): Infosys x1, Tata x1, Tata Consultancy Services x1
```

**Word boundaries.** `Tata` does not match inside `Tatasky` — a substring match would
redact an unrelated word and understate the count.

**The report counts what was replaced**, per name, so a caller can see that a document
contained four mentions of one entity and none of another.

## The test that makes it redaction

Replacing text in a model is not redaction if the name survives in the file.

```
name in bytes: False | marker in bytes: True
```

The test redacts a document, **writes it**, and reads the raw bytes. The same for
`.docx` — the assertion is on `word/document.xml`, not on the model.

## The benchmark

```
names=20  mentions=500  redact_ms=22.40  replaced=500  leaked_in_pdf=0
```

500 mentions of 20 names in **22.4 ms**, and **`leaked_in_pdf=0`** — the benchmark
writes a PDF after redacting and counts how many of the 20 names survive in the bytes.
A redactor that scores 500 replaced and 3 leaked would be worse than useless, and this
is the number that says so.

## One decision worth stating

**A formula is not rewritten.** Redacting a `.xlsx` touches string cells only:

```
cell A1 = "Infosys"  ->  "[REDACTED]"
cell B1 = =LEN(A1)   ->  =LEN(A1)      unchanged
```

Rewriting `=LEN(A1)` because a name appeared in a neighbouring cell would break the
sheet, and a formula's text is **structure, not prose**.

## Errors found and fixed

**None.** Sixteen tests passed first time. The three rules were written down before the
code, which is now three waves running where that produced no repair.

## What this does not do

| limitation | why |
|---|---|
| redact an existing PDF's text layer | needs a PDF parser; this writes documents |
| redact an image | OCR is a seam with no binary here |
| find the names itself | a caller passes them; `prose.extract` can supply them |
| keep the document readable | the marker is fixed-width, not the name's width |
| un-redact | not possible by design |

## Phase 1, closed — 8 of 8

| part | result |
|---|---|
| 6 `.docx` | 1.07 ms write, 3.78 ms read, stdlib |
| 7 `.xlsx` | types intact, **formulas never evaluated** |
| 8 `.pptx` | opens, text visible — **2 bugs only a converter found** |
| 9 PDF | 2.41 ms/10 pages, no library |
| 10 PDF forms | **readable *and* visible** |
| 11 OCR | detection free; **the install hint is tested** |
| 12 formulas | 24 µs each, never evaluated |
| 13 redaction | 22.4 ms, **`leaked_in_pdf=0`** |

**Every part added no dependency.** The whole of Phase 1 is standard library — asserted
by a test that reads `pdf.py`'s own source for `reportlab`, `fpdf`, `weasyprint` and
`pymupdf`.

## Checklist

- [x] the longest name wins (tested — the clause that makes it redaction)
- [x] a name inside another word is not replaced (tested)
- [x] case-insensitive, every occurrence counted (tested)
- [x] the report names each entity (tested)
- [x] **the name is absent from the written bytes** — PDF and DOCX (tested)
- [x] a formula is not rewritten (tested)
- [x] redacting twice does not double-count (tested)
- [x] benchmarked: 22.4 ms, `leaked_in_pdf=0`
