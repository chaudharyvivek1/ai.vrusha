# Part 7 — `.xlsx` read and write

**Wave 79 · `vrusha/docs/xlsx.py`, `bench/registry.py`, `tests/test_xlsx.py`**
**Phase 1 (documents), part 2 of 8**

## The acceptance test has two clauses, and the second is the interesting one

> *a sheet round-trips with types intact; **a formula is preserved as a formula***

The second clause is the project's oldest rule in its strongest form: **formulas never
use `eval`.** Here that means a formula is read as *text*, written back as *text*, and
**never computed**:

```
formulas: ['=SUM(B2:B3)']
row4: [(None, 'blank', ''), (None, 'formula', '=SUM(B2:B3)')]
```

`Cell.value` is `None` for a formula. A caller that wants the number must evaluate it
with something that is not this module — and a test asserts the written XML contains
`<f>1+1</f>` and **not** `<v>2</v>`.

## Types are kept, because `1` and `"1"` are not the same

| type | example |
|---|---|
| `string` | `"steel"` |
| `number` | `1200`, `800.5` |
| `bool` | `True` |
| `formula` | `=SUM(B2:B3)` |
| `blank` | `None`, **not** `""` |

A spreadsheet where `1` and `"1"` are the same is a spreadsheet that loses money, and
an empty cell that reads as `""` becomes a cell that looks like an empty string.

## The benchmark

```
write_ms=6.82  read_ms=11.63  rows=200  formulas=200
```

200 rows × 3 columns, every third cell a formula: **6.82 ms to write, 11.63 ms to
read**. Reading is slower than writing because it parses XML and resolves shared
strings; both are far below any retrieval cost.

## A bug avoided by knowing the format

A sheet's cells carry an `r` attribute (`A1`, `C3`). A reader that appended cells in
order would **shift every row after a blank leftwards** — the classic spreadsheet bug,
and one that silently changes a number's meaning. Cells are placed by their reference
and gaps are filled with blanks.

## Errors found and fixed

**One, in my own check:** I wrote `Cell(formula=..., 'type': 'formula')` — a dict
literal in a call. It failed immediately and never reached the tests. Recorded because
it is the kind of thing a copied example propagates.

## What this does not do

| limitation | why |
|---|---|
| evaluate a formula | never — that is the rule |
| date cells | `EPOCH` and `timedelta` are defined; a date is not yet read as a `date` |
| styles, number formats | not kept |
| charts, drawings, pivot tables | dropped, and listed in `Workbook.dropped` |
| shared strings on write | written inline, which is valid and simpler |

## Checklist

- [x] a sheet round-trips (tested)
- [x] **a formula is preserved as a formula, never evaluated** (tested both ways)
- [x] types survive: string, number, float, bool, blank (tested)
- [x] a blank is `None`, not `""` (tested)
- [x] two sheets survive (tested)
- [x] unicode survives (tested)
- [x] a non-xlsx is refused by name (tested)
- [x] cells are placed by reference, so a blank does not shift a row
- [x] benchmarked: 6.82 ms write, 11.63 ms read
- [ ] Part 8: `.pptx`
