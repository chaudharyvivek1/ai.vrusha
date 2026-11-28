# Part 8 — `.pptx` build

**Wave 80 · `vrusha/docs/pptx.py`, `bench/registry.py`, `tests/test_pptx.py`**
**Phase 1 (documents), part 3 of 8**

## The acceptance test is "it opens", and that changed everything

A writer can emit XML it can parse itself and PowerPoint rejects. **A round-trip
through this module's own reader would prove nothing**, so the test converts the deck
with LibreOffice and reads the pages back.

That test caught two bugs that a self-round-trip would have hidden.

## Bug 1 — the deck opened and showed nothing

The first version converted to a 2-page PDF with **zero characters of text**. The
shapes were there in the XML, positioned correctly, with the text inside them. They
were **invisible**: a shape with no `<p:style>` inherits no text colour, and against
the master's white background that renders as nothing.

Fixed by giving every run an explicit fill:

```xml
<a:rPr lang="en-IN" sz="3200" b="1">
  <a:solidFill><a:srgbClr val="000000"/></a:solidFill>
</a:rPr>
```

## Bug 2 — an off-by-one that made slide 1 show slide 2

```
page 0: 'Detail\n• Steel 1200\nitem\ncost\nsteel\n1200\n'
page 1: ''
```

The deck opened, **showed one slide twice and left the other blank**. `rId1` is the
slide master, so slides start at `rId2`; the code wrote `rId{index + 2}`, pointing
slide 1 at `rId3` (which is slide 2) and slide 2 at `rId4`, which does not exist.

```python
- slides = "".join(f'<p:sldId id="{255 + index}" r:id="rId{index + 2}"/>' ...)
+ slides = "".join(f'<p:sldId id="{255 + index}" r:id="rId{index + 1}"/>' ...)
```

After the fix:

```
page 0: 'Quarterly review\n• Revenue grew 12%\n• Costs flat\n'
page 1: 'Detail\n• Steel 1200\nitem\ncost\nsteel\n1200\n'
```

**Both bugs were invisible to every check that did not open the file.** That is the
whole argument for testing a writer with a reader it did not write.

## What is built

- a **title** box, **bullets** (as `•`-prefixed lines), and a **table** per slide
- the parts a deck needs before it needs a slide: master, layout, theme
- 16:9 (`13.333in × 7.5in`), explicit black text, escaped `<`, `>`, `&`, `"`

## The benchmark

```
write_ms=51.05  slides=20  opens=1
```

20 slides with bullets and a table each: **51 ms to write**, and `opens=1` — the
benchmark records whether LibreOffice could open it, so a deck that writes but does
not open is a benchmark failure rather than a number.

## What this does not do

| limitation | why |
|---|---|
| images | not placed |
| real bullet lists | `•` in text, not DrawingML paragraph properties |
| notes, transitions, animations | not written |
| reading a `.pptx` | this part is write-only, per the plan |
| speaker notes | not written |

## Checklist

- [x] a deck with a title slide, bullets and a table **opens** (tested via LibreOffice)
- [x] the slides appear in the order they were added (tested)
- [x] **the text is visible, not just present** (the invisible-text bug)
- [x] every slide has a relationship that exists (the off-by-one bug)
- [x] an empty deck still writes one slide (tested)
- [x] text is escaped (tested)
- [x] the benchmark records `opens`, not only `write_ms`
- [ ] Part 9: PDF generation
