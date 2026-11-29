# V4 Part 43 — DocVQA-shaped: a fact inside a document this project wrote

**Wave 99 · `vrusha/docs/read.py`, `vrusha/docs/pdf.py`, `tests/test_docvqa.py`**
**Closes V4 Phase A.**

## The gap this found before writing any test

```
grep -rn "docs\.\(docx\|xlsx\|pdf\)" vrusha/ --include=*.py | grep -v "vrusha/docs/"
  (nothing)
```

**Nothing connected the document writers to the retriever.** Phase 1 built `.docx`,
`.xlsx`, `.pptx` and PDF readers and writers across eight waves; the ingest path predates
all of them. A `.docx` in a folder was **invisible to the pipeline that was supposed to
read it.**

`vrusha/docs/read.py` is the bridge: `read_file()`, `read_folder()`, `summary()`, and a
`Reading` that carries what came out **and what did not**.

## The measurement

```
files=2  read=2  chars=2,823  answered=2
```

A `.docx` and a PDF, each written by this project, each read back, each ingested, and a
question about a fact that exists **only inside them** is answered.

## Two real bugs, both found by the test

### 1. Ingest rejects a document under 120 words

```
size: 9 words, minimum 120
```

A one-line fact in a `.docx` — *"Revenue was 1,00,000 rupees."* — never reaches the
retriever. **For document QA that is the normal case**: a receipt, a form with one field, a
one-line memo. The floor is a deliberate ingest guard against navigation chrome and it is
**wrong for documents**, where a short file is usually a short document rather than a menu.

Not changed here (it is a policy decision with a corpus-wide effect), but **pinned by a
test** so it is a known limit rather than a surprise.

### 2. The PDF writer did not wrap text

```
a 180-word paragraph  ->  35 words extracted
```

`_text_ops()` drew the whole paragraph as **one line**. It ran off the right of the page and
the reader clipped it: **the text was in the file and invisible** — the same failure as the
`.pptx` writer's missing text colour (wave 80) and the PDF form's missing appearance
stream (wave 82), in a third place.

Fixed with `wrap()` — a width heuristic that errs narrow — and `T*` leading. **35 words →
237 words** from the same paragraph.

**Three formats, three "present but invisible" bugs.** That is now a pattern worth naming:
*a writer's output must be read back by a reader that was not written for it.*

## The CI failure, and it is the same lesson a third time

CI failed on this PR: `3 files, 2 read` — because **CI has no PyMuPDF**, so the PDF reader
returned a `reason` instead of text. Locally it passed, because PyMuPDF is installed here.

That is the **third** optional-dependency failure in this project: Pillow in wave 61, Pillow
again in wave 94, PyMuPDF now. Each time the fix was `importorskip` or a tolerant assertion,
and each time the lesson was written down. **A written lesson without a check is not a
check** — the missing piece is a test that runs the suite *without* the optional extras
installed, and that is worth more than a fourth note.

## What this does not do

| limitation | why |
|---|---|
| a real DocVQA dataset | needs images of documents; this is text-layer only |
| `.pptx` in the folder | **fixed in wave 112** — a reader now exists; see `docs/work/pptx-reader.md` |
| the 120-word floor | a policy decision, pinned by a test rather than changed |
| OCR'd scans | `scan.py` finds them; the engine declines |
| tables as structure | a table becomes `a \| b` text, not rows |

## Checklist

- [x] the readers are connected to ingest (this module is the connection)
- [x] **a fact in a `.docx` is retrieved** (tested)
- [x] **a fact in an `.xlsx` is retrieved** (tested)
- [x] **a fact in a PDF is retrieved** (tested, after the wrap fix)
- [x] all three formats from one store (tested)
- [x] an unreadable file says why (tested)
- [x] a corrupt `.docx` says why (tested)
- [x] **the 120-word floor pinned by a test**
- [x] **the PDF wrap bug fixed** — 35 words → 237
- [x] benchmarked: 2 files, 2,823 chars, 2 of 2 answered
