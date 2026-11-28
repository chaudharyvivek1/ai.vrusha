# Part 10 — PDF form fill

**Wave 82 · `vrusha/docs/pdf.py`, `bench/registry.py`, `tests/test_pdf_form.py`**
**Phase 1 (documents), part 5 of 8**

## The acceptance test has a hidden second clause

> *a filled field is readable by the same PDF reader that wrote it*

That is the first clause. The second is unstated and is the one that breaks in
practice: **a value that is present can still be invisible.**

A field's `/V` is what a **program** reads. Its `/AP` (appearance stream) is what a
**person** sees. Set the value alone and most readers draw nothing — the field looks
empty while reporting its value correctly to code. That is the same failure as the
invisible `.pptx` text in wave 80, in a different format.

So `write_form()` builds **both**, and the tests check **both**:

```
readable: 10   visible: 10
```

## What was built

- `Field(name, value, x, y, width, height, size)` with its `/Rect`
- an **AcroForm** in the catalog, listing every field, with `/NeedAppearances false`
  — telling a reader to build appearances itself is how a form ends up drawn
  differently in every viewer
- an **appearance stream** per field: `/AP << /N … >>`, a form XObject drawing the
  value in Helvetica at the field's own size
- `/Annots` on the page, so the widgets are attached to something
- `read_fields()` — reads the values back **with PyMuPDF**, a reader this module did
  not write

## The benchmark

```
write_ms=1.29  fields=10  readable=10  visible=10
```

Ten fields in **1.29 ms**, and the two flags are the point: `readable` counts what a
reader returns, `visible` counts what appears in the rendered page text. **A form that
scores 10 and 0 would be a form that lies**, and the benchmark would say so.

## Errors found and fixed

**None.** The appearance-stream rule was written down before the code — the wave 80
lesson — and the tests passed first time.

## What this does not do

| limitation | why |
|---|---|
| checkbox, radio, choice fields | text fields only; `/FT` is always `/Tx` |
| multi-line or rich text | one line, one font |
| validation, calculation, JavaScript | not written |
| filling an **existing** PDF | this writes forms, it does not edit them |
| non-WinAnsi values | the same `?` limit as the text writer |
| flattening a form into static text | not offered |

The fourth row is worth stating plainly: **this is a form *writer*, not a form
*filler*.** Filling someone else's PDF needs a parser that preserves the parts it does
not understand, which is a different and much larger job.

## Checklist

- [x] the fields are readable by an independent reader (tested)
- [x] the values are readable (tested)
- [x] **the values are visible on the page** (tested — the clause that breaks)
- [x] `/AP`, `/AcroForm` and `/NeedAppearances false` are in the file (tested)
- [x] an empty value is still a field (tested)
- [x] a form with no fields writes a plain page (tested)
- [x] `(`, `)` and `\` in a value survive (tested)
- [x] benchmarked: 1.29 ms for 10 fields, `readable=10 visible=10`
- [ ] Part 11: OCR
