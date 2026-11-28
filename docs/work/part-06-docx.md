# Part 6 — `.docx` read and write

**Wave 78 · `vrusha/docs/docx.py`, `bench/registry.py`, `tests/test_docx.py`**
**Phase 1 (documents), part 1 of 8**

## The rule every document part follows

**Lazy import, so `import vrusha` gains no dependency.** A `.docx` is a zip of XML,
and reading one needs `zipfile` and `xml.etree.ElementTree` — both standard library.
So this module adds **nothing** to the core, and `pip install vrusha` stays one
package with numpy.

## What round-trips

| kept | how |
|---|---|
| paragraphs | text and style name |
| **headings** | level 1–9, from `Heading1`-style ids |
| **bold** | per run, not per paragraph |
| tables | rows of cell text |
| unicode | `₹`, Devanagari, em dashes |

```
summary: {'paragraphs': 3, 'headings': 2, 'tables': 1, 'cells': 4,
          'bold_runs': 1, 'dropped': 0}
headings: [(1, 'Report'), (2, 'Detail')]
bold para: 'plain bold end' True
table: [['a', 'b'], ['1', '2']]
```

## What is dropped, and why it says so

Images, footnotes, fields, comments and numbering definitions are **not** kept, and
`Document.dropped` lists the parts that were present and ignored.

A reader that silently loses a picture is worse than one that says it cannot see it.
The test writes a document, adds a PNG to the zip by hand, and asserts `dropped`
mentions `media`.

## The heading rule is wider than it looks

```python
HEADING = re.compile(r"^(heading|titre|berschrift|t[íi]tulo)\s*([1-9])$", re.I)
```

Word writes `Heading1` in English and `Titre2` or `berschrift1` in other locales.
A reader matching only `Heading1` would miss most non-English documents, which is
exactly the kind of bug that only shows up on someone else's file.

## The benchmark

```
write_ms=1.07  read_ms=3.78  paragraphs=80  cells=40
```

An 80-paragraph document with a 10×4 table: **1.07 ms to write, 3.78 ms to read**.
Reading is slower because it parses XML; both are far below any retrieval cost, so a
document can be read on the ingest path without thought.

## Errors found and fixed

**One, caught by the coverage rule:** `vrusha/docs/__init__.py` had no benchmark. It
is a package marker, so it got an exemption **with a reason** rather than a fake
benchmark — the rule working as designed.

## What this does not do

| limitation | why |
|---|---|
| images | dropped, and reported |
| styles beyond headings | a custom style name is preserved but not interpreted |
| `.docm`, `.dotx` | not tested; they are the same container with extra parts |
| footnotes and comments | dropped, and reported |
| writing a *real* Word document with numbering | the output is minimal by design |

## Checklist

- [x] a document round-trips with headings, tables and bold intact (tested)
- [x] heading levels 1–9, including non-English style ids (tested)
- [x] bold is per run (tested: `[False, True]`)
- [x] unicode survives (tested)
- [x] `<`, `>` and `&` are escaped, not injected (tested)
- [x] a non-docx is refused by name (tested)
- [x] dropped parts are reported (tested)
- [x] **no dependency added** — standard library only
- [x] benchmarked: 1.07 ms write, 3.78 ms read
- [ ] Part 7: `.xlsx`
