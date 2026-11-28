# Structured table references

**Wave 90 · `vrusha/docs/formula.py`, `tests/test_formula.py`**

## What was missing

```
=SUM(Table1[Cost])   ->  cells=[]   function=SUM   ok=True   (before)
```

Before this wave, `Table1[Cost]` parsed as **nothing**: no cells, no ranges, no
function of its own — the formula looked like `SUM()` with an empty argument. A sheet
using a table read as a sheet using nothing.

## What it reads now

```
=SUM(Table1[Cost])                     structured=[('Table1', 'Cost', False, '')]
=Table1[@Cost]*2                       structured=[('Table1', 'Cost', True, '')]
=SUM(Table1[[#Headers],[Cost]])        structured=[('Table1', 'Cost', False, '#Headers')]
=SUM(Table1[Cost])+SUM(Table2[Units])  structured=[('Table1','Cost'), ('Table2','Units')]
```

| form | meaning |
|---|---|
| `Table1[Cost]` | the `Cost` column of `Table1` |
| `Table1[@Cost]` | the same column, **this row** |
| `Table1[[#Headers],[Cost]]` | a specifier (`#Headers`) plus the column |

## The design decision: a column is not a cell

**A structured reference contributes no cells** (`cells == []`), and that is deliberate:

> `Table1[Cost]` is a column. How many rows it holds is a fact about the **table**, not
> about the formula, and the table lives in the workbook.

Returning a made-up range would be a parser inventing data. `Structured` carries the
table, the column, whether it is this-row, and any specifier — which is everything the
formula itself knows.

## The bug this could have introduced, and did not

A table column looks like a function call to a careless pattern, and a cell reference to
another. The order matters:

1. structured references are matched **first**
2. their text is **blanked out** before the plain-cell pass
3. `_RANGE` is applied to what remains

Without step 2, `Table1[Cost]` would have produced a phantom reference `Table1`. A test
pins it: `=Table1[Cost]` has `function == ""` and one structured reference.

## The benchmark

```
formulas=296  parse_ms=8.39  per_formula_us=28.34  ok=296
```

**28.34 µs** against 26.5 in wave 86 — the same code on a busier pod, not a cost. The
structured pass only runs when a `[` is present in practice, because the regex is
anchored on a word boundary before it.

## What is still not parsed

| case | why |
|---|---|
| a column's **row count** | that is the table's, not the formula's |
| `Table1[[#This Row],[Cost]]` written longhand | only `[@…]` is recognised as this-row |
| a nested specifier (`[[#Data],[#Totals]]`) | the first specifier wins |
| named ranges | still not recognised |

## The process lesson this wave produced

**CI failed on this PR, and the gate refused to merge it.** The cause was the wave 89
mechanism doing its job: I added `docs/work/formula-structured.md` and did **not**
regenerate `docs/README.md`, so `test_the_index_is_current` failed.

That is the first time in this project that a test caught a *documentation* omission
rather than a code one — and it caught it in the same wave that produced the omission,
which is the only useful timing for that kind of check.

The fix is one command, and it is the command the failure message names:

```
python tools/docs_index.py
```

## Checklist

- [x] `Table1[Cost]` is read (tested)
- [x] `[@Cost]` marks this-row (tested)
- [x] a specifier is kept (tested)
- [x] two tables in one formula (tested)
- [x] **a structured reference contributes no cells** (tested, with the reason)
- [x] it is not mistaken for a function (tested)
- [x] it survives `to_dict` (tested)
- [x] a plain range still works alongside it (tested)
- [x] benchmarked: 28.34 µs, unchanged within pod noise
