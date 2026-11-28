# Part 9 — PDF generation

**Wave 81 · `vrusha/docs/pdf.py`, `bench/registry.py`, `tests/test_pdf.py`**
**Phase 1 (documents), part 4 of 8**

## What was built

Text, tables and page numbers — **written directly, with no library**:

| | |
|---|---|
| text | the base-14 fonts (Helvetica, Times, Courier), so nothing is embedded |
| tables | rows and columns drawn as lines, cells as text |
| page numbers | `Page 3 of 7`, which needs the total and is therefore written last |

The file is a hand-built object graph: catalog, page tree, four font objects, one
content stream per page, and an `xref` table with the byte offset of every object.

## The acceptance test, and the two things it checks

```
pages: 2  | summary: {'pages': 2, 'tables': 1}
p0: 'Quarterly report\nRevenue grew 12% (approx)\nitem\ncost\nsteel\n1200\n...'
p1: 'Appendix\nA backslash \\ and a paren ) test\nPage 2 of 2\n'
```

**It opens** (PyMuPDF reads it) and **the text extracts** — the same rule as the
`.pptx` writer, for the same reason: a writer's own opinion about its output is worth
nothing.

## Escaping is not optional

`(`, `)` and `\` end a string in a PDF content stream. A document with a stray bracket
in it would corrupt **every byte after it**, and the file would still start with
`%PDF-`. The test writes `a (b) c \ d` and reads it back.

Characters outside WinAnsi (₹, Devanagari) become `?` rather than corrupt bytes, and
that is a documented limit rather than an accident: embedding a font is what would fix
it, and embedding a font is a dependency.

## The benchmark

```
write_ms=2.41  pages=10  opened_pages=10  kb=8.5
```

Ten pages with a heading, body text and a table each: **2.41 ms and 8.5 KB**. The
benchmark records `opened_pages`, so a PDF that writes but does not open reads as `0`
rather than as a fast number.

## Errors found and fixed

**None in the writer.** The object graph and the xref came out right first time, and
the ten tests passed — helped by having written the `.pptx` writer first and learned
that the file must be opened by something else before it can be called working.

## What this does not do

| limitation | why |
|---|---|
| embed a font | that is the dependency the rule forbids |
| non-WinAnsi text | becomes `?`; see above |
| images | not written |
| links, encryption, accessibility tags | not written |
| reflow text across pages | a caller chooses the page breaks |

## Checklist

- [x] the PDF opens and the page count is right (tested)
- [x] text extracts (tested)
- [x] a table is drawn and its cells are readable (tested)
- [x] **page numbers say the total** (tested), and can be turned off (tested)
- [x] `(`, `)` and `\` do not corrupt the file (tested)
- [x] unrepresentable characters become `?` (tested)
- [x] an empty document still writes one page (tested)
- [x] **no dependency** — asserted by reading the module's own source (tested)
- [x] benchmarked: 2.41 ms for 10 pages, `opened_pages=10`
- [ ] Part 10: PDF form fill
