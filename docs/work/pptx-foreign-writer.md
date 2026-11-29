# The `.pptx` reader against a foreign writer

**Wave 113 · `tests/test_pptx_read.py`**

## The gap wave 112 named

> *"This reader targets **this writer's** subset. A deck from PowerPoint has layouts,
> placeholders and nested groups, and it **has not been tested against a real PowerPoint
> file**."*

A round-trip through the module's own writer proves nothing about that — it is the same
subset on both sides.

## What was done instead

**LibreOffice re-writes the deck.** `mine.pptx → odp → pptx` gives a file with LibreOffice's
own **layouts, placeholders and slide master** — a writer that is not this one.

```
mine.pptx     21,493 bytes  (after LibreOffice's export)
read:         kind=pptx  chars=69  tables=2  reason=""
text:         Quarterly review / Revenue grew 12% / Costs flat
              item | cost / steel | 1200 / Appendix / A backslash \ and a paren ) test
```

**Every piece survived: both slides, the bullets, the table, and the escaped characters.**

## What this does and does not establish

| established | not established |
|---|---|
| the reader is not tied to this writer's exact XML | **a real PowerPoint file** — LibreOffice is a third writer, not that one |
| placeholders and layouts do not break it | nested groups and SmartArt |
| a re-saved deck still yields its text | a deck with images only |

**LibreOffice is not PowerPoint, but it is not this writer either — and that is the property
that matters.** A reader that only handles its own output is a round-trip, not a reader.

## Why it is a skip, not a failure

The three tests are `skipif(shutil.which("soffice") is None)`. CI installs LibreOffice in the
`extras` workflow (wave 111), so **they run there and skip in the minimal one** — which is
exactly the split the two workflows exist to create.

## The one thing this cost

**32 seconds** for three tests, because LibreOffice starts twice per case. That is why the
fixture re-saves **once per test** rather than once per session — a module-scoped fixture
would be faster and would share a mutable file between tests, which is the kind of saving
that produces order-dependent failures.

## Checklist

- [x] the reader tested against **a writer that is not this one** (tested, 3 cases)
- [x] both slides, the bullets, the table and the escapes survive (tested)
- [x] skipped where LibreOffice is absent, run where it is (tested)
- [x] **what this still does not establish** — a real PowerPoint file — stated
- [x] the 32-second cost recorded, and why the fixture is per-test
