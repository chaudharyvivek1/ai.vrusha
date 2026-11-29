# A fact inside a generated document

**Benchmark:** `docvqa` · **measures:** a fact inside a generated document, retrieved · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| `files` | 2 |
| `read` | 2 |
| `chars` | 2,823 |
| **`answered`** | **2** |

## What each number is

A `.docx` and a PDF, each **written by this project**, each read back and ingested, then a
question about a fact that exists only inside them is asked. `answered=2` means both were
found.

## Why this report exists

**Nothing connected the document writers to the retriever until wave 99.** Phase 1 built
the readers and writers; the ingest path predates them. A `.docx` in a folder was invisible.

## What it does not measure

A real DocVQA dataset (needs images of documents; this is text-layer only) - `.pptx` (the
writer exists, the reader does not) - OCR'd scans - tables as structure rather than text.

## The two bugs it found

1. **Ingest rejects a document under 120 words** -- a one-line fact in a `.docx` never
   reaches the retriever, which is the *normal* case for document QA.
2. **The PDF writer did not wrap text** -- a 180-word paragraph extracted as 35 words. The
   text was in the file and invisible, the same failure as the `.pptx` text colour and the
   PDF form's appearance stream.
