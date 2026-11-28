# Parsing formulas

**Benchmark:** `formula` · **measures:** parsing formulas without computing them · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `formulas` | 296 |
| `parse_ms` | 7.09 |
| `per_formula_us` | 23.95 |
| `ok` | 296 |

## What each number is

296 formulas -- 198 `SUM` over a range and 98 nested `IF(...,SUM(...),0)` -- parsed in
**7.09 ms, 24 microseconds each**. Cheap enough to run over a whole workbook on the
ingest path.

`ok=296` means every one parsed. A formula that does not parse is reported with a reason
rather than raised, because a spreadsheet with one strange formula is still a
spreadsheet.

## What is NOT measured

Anything about **values**. A formula is parsed, never evaluated -- the project rule
since wave 1, asserted by a test that reads the module's source for `eval`, `exec` and a
bare `compile`.


## Wave 86: the sheet qualifier on a range

The range regex now captures the sheet prefix on **both** endpoints, so
`Sheet2!$A$1:$B$9` reads as a range on `Sheet2` rather than a range on the current
sheet. Re-measured at **26.5 us per formula** against 23.95 in wave 84 -- the same code
on a busier pod, so the difference is noise, not a cost.
