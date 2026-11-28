# Reading and writing a .xlsx

**Benchmark:** `xlsx` · **measures:** reading and writing a .xlsx · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `write_ms` | 6.82 |
| `read_ms` | 11.63 |
| `rows` | 200 |
| `formulas` | 200 |

## What each number is

200 rows x 3 columns, every third cell a formula: **6.82 ms to write, 11.63 ms to
read**, on the standard library alone.

Reading is slower because it parses XML and resolves shared strings. Both are far below
the 10.66 ms retrieval.

## The rule this benchmark also protects

A formula is written as `<f>` and **never** as a computed `<v>`. A test asserts that
directly: the written XML for `=1+1` contains `<f>1+1</f>` and not `<v>2</v>`.
