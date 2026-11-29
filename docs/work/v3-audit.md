# V3, audited before V4 starts

**Wave 96 · `tests/test_pdf.py`, `docs/work/README.md`**

## What was checked

The instruction was to *complete V3 fully before starting V4*, so V3 was audited rather
than trusted.

| check | result |
|---|---|
| the register has a row for every part 1–40 | **40 of 40** |
| every row is marked `[x]` | **yes** |
| every part has a work log | 39 files for 40 parts (27 and 28 share one, by design) |
| the full suite | **1020 passed, 4 skipped** — after one fix |
| every benchmark registered | **40** |
| the docs index is current | **yes** (tested) |

## The one thing that was broken

```
FAILED tests/test_pdf.py::test_no_dependency_is_imported_by_this_module
  AssertionError: pymupdf is imported by the writer
```

**The test was wrong, not the code.** It searched `pdf.py`'s source text for the string
`pymupdf`, and wave 82's `read_fields()` mentions it in an error message while
*lazy*-importing it inside the function — which is the exact pattern the project
mandates: *"lazy import, so `import vrusha` gains nothing."*

**A test that forbids a word instead of an import forbids the documentation of the rule it
is enforcing.**

Fixed by parsing the module with `ast` and asserting that the forbidden names are not in
the **module-level** imports. A second test now asserts the lazy import still exists, so
the rule is checked in both directions.

## What the audit says about V3

**40 of 40 parts are done, and the register is now accurate** — wave 93 corrected 15 rows
that were wrongly `[ ]` and two rows for parts nobody built, and wave 95 closed Part 39's
shortfall (44 → 10,000 fuzz inputs).

**One test was enforcing the wrong thing for fourteen waves** — written in wave 81 and
never contradicted until a part added a lazy import. It survived because nothing in
between needed a dependency, which is exactly why it took a fresh audit to find.

## What this does not check

| not checked | why |
|---|---|
| that every claim in a work log is true | that is what the benchmarks are for, and they are re-run in CI |
| that every benchmark still produces the same numbers | pod variance; wave 75 established the range |
| that the 4 skipped tests could pass here | they need torch, sqlite-vec, trafilatura — all optional extras |

## Checklist

- [x] the register is complete and accurate (40 rows, all `[x]`)
- [x] the full suite passes: **1020 passed, 4 skipped**
- [x] all 40 benchmarks registered
- [x] the one failing test fixed, and the reason it was wrong recorded
- [x] **V3 declared complete before V4 begins**
