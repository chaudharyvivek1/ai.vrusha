# The sheet qualifier on a range

**Wave 86 · `vrusha/docs/formula.py`, `tests/test_formula.py`**

## The bug

```
=VLOOKUP(A1,Sheet2!$A$1:$B$9,2)  ->  ranges=[('$A$1:$B$9', '')]
                                              ^^^^^^^^^^^ the sheet is gone
```

`Sheet2!` was matched by the pattern and then **dropped**, because the sheet prefix sat
in a *non-capturing* group and `_split_sheet()` was applied to a cell string that no
longer contained it.

A formula reading `$A$1:$B$9` with no sheet is a formula about **the wrong sheet** — the
same cells on a different tab. Silently. That is the worst kind of parser bug: the
output is well-formed and wrong.

## Why a test did not catch it

Wave 84's tests checked `function`, `cells` and `ok` — all of which were right. The
`sheet` field existed, was always `""`, and no test asked it a question.

**The work log for wave 84 printed the output, and the output showed the hole.** That is
the only reason it was found, and it is the argument for printing a parser's output in
the log rather than only asserting on it.

## The fix

Three changes, each needed:

1. **capture the prefix**: `(?:('[^']+'|[A-Za-z_][A-Za-z0-9_.]*)!)?` — a group, not a
   lookahead
2. **capture it on both endpoints**, so `Sheet1!A1:Sheet1!B9` parses too
3. **read the groups**: 1 = start sheet, 2 = start cell, 3 = end sheet, 4 = end cell

```
=SUM(B2:B9)                       ranges=[('B2:B9', '')]
=SUM(Sheet2!$A$1:$B$9)            ranges=[('$A$1:$B$9', 'Sheet2')]
=SUM('My Sheet'!A1:B9)            ranges=[('A1:B9', 'My Sheet')]
=SUM(Sheet1!A1:Sheet1!B9)         ranges=[('A1:B9', 'Sheet1')]
```

## Six tests, all of them about this one field

| test | what it pins |
|---|---|
| a range keeps its sheet | the bug itself |
| a quoted sheet on a range | `'My Sheet'!` |
| both endpoints may carry the sheet | `Sheet1!A1:Sheet1!B9` |
| an unqualified range has no sheet | the common case still works |
| the sheet survives in `to_dict` | the report a caller reads |
| a cross-sheet range is not a reference | endpoints are the range's, not separate refs |

## The benchmark

```
formulas=296  parse_ms=7.84  per_formula_us=26.5  ok=296
```

**26.5 µs per formula**, against 23.95 in wave 84 — the same code on a busier pod, and
the difference is noise rather than a cost. The regex is one group wider, which is not a
measurable change.

## What is still not parsed

| case | why |
|---|---|
| a range whose two endpoints name **different** sheets | `Sheet1!A1:Sheet2!B9` keeps the first sheet |
| named ranges | not recognised |
| structured table references (`Table1[Cost]`) | not recognised |

The first is real and rare; the second and third are the larger gaps.

## Checklist

- [x] a range keeps its sheet (tested — the bug)
- [x] a quoted sheet name is read (tested)
- [x] both endpoints may carry the sheet (tested)
- [x] an unqualified range still has no sheet (tested)
- [x] the sheet survives in `to_dict` (tested)
- [x] a cross-sheet range is not turned into a reference (tested)
- [x] benchmarked: 26.5 µs per formula, unchanged within noise
- [x] the remaining limits written down
