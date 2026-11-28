# Part 12 — spreadsheet formulas as data

**Wave 84 · `vrusha/docs/formula.py`, `bench/registry.py`, `tests/test_formula.py`**
**Phase 1 (documents), part 7 of 8**

## What it does

`xlsx.py` (wave 79) already keeps a formula as **text**. This reads its **structure**:

```
=SUM(B2:B9)                      fn=SUM      cells=['B2', 'B9'] ok=True
=A1+B1*2                         fn=-        cells=['A1', 'B1'] ok=True
=IF(A1>10,SUM(B1:B3),0)          fn=IF       cells=['A1', 'B1', 'B3'] ok=True
=VLOOKUP(A1,Sheet2!$A$1:$B$9,2)  fn=VLOOKUP  cells=['A1', '$A$1', '$B$9'] ok=True
=SUM(B2:B9                       fn=SUM      cells=['B2', 'B9'] ok=False  not closed
```

That is what a pipeline needs in order to reason about a sheet **without running it**:
*which cells does this cell depend on*, *which functions does this workbook use*, *is
this a total of the column above it*.

## The rule, asserted at the source level

A test reads the module's own source and asserts there is no `eval(`, no `exec(` and no
bare `compile(`. **My first version of that test failed on `re.compile(`** — the check
had to become `(?<!re\.)\bcompile\s*\(` to be precise enough to be useful. A test that
flags a regex is a test that gets deleted.

## The benchmark

```
formulas=296  parse_ms=7.09  per_formula_us=23.95  ok=296
```

296 formulas parsed in **7.09 ms — 24 µs each**. Cheap enough to run over a whole
workbook on the ingest path.

## Refusals, not exceptions

| input | result |
|---|---|
| `=SUM(B2:B9` | `ok=False`, "a function call is not closed" |
| `gibberish here` | `ok=False`, "no function, reference, number or operator found" |
| `""` | `ok=False`, "empty formula" |

**A spreadsheet with one strange formula is still a spreadsheet.** Raising would make
the whole workbook unreadable because of one cell.

## The honest limit, visible in the output above

```
=VLOOKUP(A1,Sheet2!$A$1:$B$9,2)  cells=['A1', '$A$1', '$B$9']
```

The **sheet qualifier on a range is lost**: the range regex starts at `$A$1`, so the
`Sheet2!` prefix is dropped. A single cell keeps its sheet (`Sheet2!A1` reads
correctly); a *range* does not. Recorded rather than hidden, and it is the next fix in
this module.

> **Fixed in wave 86.** The prefix is now captured (on both endpoints) and read, so
> `Sheet2!$A$1:$B$9` keeps its sheet. See `docs/work/formula-sheet-qualifier.md`.

## What this does not do

| limitation | why |
|---|---|
| evaluate | never — the rule |
| a full expression tree | the outer function and its references, not operator precedence |
| a sheet prefix on a range | see above |
| named ranges, array formulas | not recognised |
| structured table refs (`Table1[Cost]`) | **fixed in wave 90** — see `docs/work/formula-structured.md` |
| validation of a function's argument count | not attempted |

## Errors found and fixed

**One, in my own test:** the `eval`/`exec`/`compile` check flagged `re.compile(`. Fixed
with a lookbehind, and the fix is commented in the test so the next person does not
"simplify" it back.

## Checklist

- [x] a formula is parsed into function, references, ranges and operators (tested)
- [x] **it is never evaluated** — no value attribute, and the source has no `eval` (tested)
- [x] absolute references are marked (tested)
- [x] a sheet-qualified single cell is read (tested)
- [x] a nested call keeps the outer function (tested)
- [x] a range endpoint is not double-counted as a reference (tested)
- [x] malformed formulas are reported, not raised (tested)
- [x] `functions_in` and `depends_on` answer the useful questions (tested)
- [x] benchmarked: 24 µs per formula
- [x] the lost sheet qualifier on a range is written down
- [ ] Part 13: redaction
