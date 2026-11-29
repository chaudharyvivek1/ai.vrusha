# A `.pptx` reader — the writer shipped without one

**Wave 112 · `vrusha/docs/pptx.py`, `vrusha/docs/read.py`, `bench/registry.py`**

## The hole

Wave 80 built a `.pptx` **writer** and no reader. Wave 99 built `docs/read.py` and listed
`.pptx` in its suffixes:

```python
SUFFIXES = (".docx", ".xlsx", ".pptx", ".pdf", ".md", ".txt", ".csv", ".json")
```

**`read_file("deck.pptx")` returned *"`.pptx` is not a format this project reads."*** — the
suffix was advertised and then refused. A deck in a folder was invisible to the pipeline.

## What it reads now

```
Quarterly review
Revenue grew 12%
Costs flat
item | cost
steel | 1200
Appendix
A backslash \ and a paren ) test
```

Titles, bullets and table rows, in slide order. **117 characters from two slides**, and the
`docvqa` benchmark now covers three formats: **3 files, 3 read, 3 answered**.

## Three bugs, and the first two are namespace mistakes

### 1. The shape is in the *presentation* namespace, not *drawingml*

```python
root.iter(f"{_A}sp")     # drawingml `a:sp` -- finds nothing
root.iter(f"{_P}sp")     # presentationml `p:sp` -- the actual shape
```

The text **runs** are `a:t`; the **shape** containing them is `p:sp`. Iterating the wrong one
found nothing, so **every title and bullet was missed and only the tables came back** — a
reader that silently returns a third of the file and reports success.

### 2. `table or None` reached a function that iterates it

`Deck.add(..., table or None)` → `[list(row) for row in table]` → `TypeError`. Fixed on both
sides: the reader passes `[]`, and `add()` tolerates `None`.

### 3. The writer's bullet is presentation, not content

The writer prefixes `• ` for the slide. The reader returned it, so a round-trip gave
`• Revenue grew 12%` against `Revenue grew 12%`. **Stripped in the reader** — a bullet
character is how a slide looks, not what it says.

## What this does not read

| not read | why |
|---|---|
| images and shapes | the writer cannot produce them either |
| speaker notes | not written |
| formatting (colour, size, bold) | not written |
| a `.pptx` made by PowerPoint | the reader targets this writer's subset |

**The last row was the honest limit, and wave 113 narrowed it.** A deck re-saved by
**LibreOffice** — its own layouts, placeholders and master — reads back correctly: both
slides, the bullets, the table and the escapes. See `docs/work/pptx-foreign-writer.md`.

**A real PowerPoint file is still untested**, and LibreOffice is a third writer rather than
that one.

## Checklist

- [x] a deck round-trips: title, bullets, tables (tested)
- [x] slide **order** comes from the slide number, not the zip (tested)
- [x] an escaped `\` and `)` survive (tested)
- [x] `read_folder` now sees a `.pptx` (tested)
- [x] a slide with no table does not raise (tested)
- [x] the `docvqa` benchmark covers **three** formats (tested)
- [x] the bullet prefix is stripped as presentation
- [x] **the untested PowerPoint-file case stated**
