# The bug hunt — 426 lint findings, and the one that mattered

**Wave 122 · `vrusha/config.py`, `vrusha/docs/pdf.py`, `vrusha/store/chunk.py`,
`vrusha/store/prose.py`, `vrusha/eval_sets/beir.py`, `tests/test_config_defaults.py`**

## The method

Not "read everything" — that finds what you happen to look at. Instead: **let a tool list
candidates, then judge each one.**

```
python -m compileall vrusha tools bench tests     ->  clean
ruff check vrusha/ tools/ bench/ --select E,F     ->  426 findings
```

Of the 426, **373 are `E501` line-too-long** and **26 are `F401` unused import** — style, not
defects. The classes that can be *bugs* were 11:

| rule | count | why it can be a bug |
|---|---|---|
| **F601** | **2** | a dict literal with a repeated key — **one entry silently wins** |
| F402 | 1 | an import shadowed by a loop variable |
| F841 | 6 | a variable assigned and never used — a leftover, or a missing line |
| E741 | 2 | `l`, which reads as `1` |

## The bug that mattered: `DEFAULTS` had two dead blocks

```python
"extract": { "ocr": {"backend": "none"} },   # line 47
"harvest": { "max_pages": 40, "max_depth": 2, "same_domain": True,
             "min_words": 120, "search_results": 10, "extractor": ... },   # line 51
...
"extract": { "ocr": {"backend": "none"} },   # line 125  <- duplicate
"harvest": { "render": {"backend": "none"} },# line 129  <- duplicate, and it wins
```

**Python keeps the last key.** So:

```
DEFAULTS["harvest"]  ->  ['render']        # six settings silently gone
DEFAULTS["extract"]  ->  ['ocr']           # an exact duplicate of itself
```

**Nothing crashed**, because every reader used `.get(key, default)`. That is exactly why it
survived: **a broken config schema that nobody reads is still a broken schema** — it is the
file a user edits and the file `--help` describes. A user writing `harvest: {max_pages: 5}`
in their config gets a merged dict against a schema that says `max_pages` does not exist.

**Fixed** by merging the two blocks into one, with all eight keys restored:

```
['backend', 'extractor', 'max_depth', 'max_pages', 'min_words', 'render',
 'same_domain', 'search_results']
```

## The other three

**F402 — `for field in fields` shadowed `dataclasses.field`.** The module imports `field`
at the top; the loop reused the name, so every later `field.name` in that function resolved
to the *function*. Renamed to `form_field`.

**My own rename then broke nine tests**, because the f-string lines used a different
indentation than my replacement assumed — the `field.name`, `field.value`, `field.rect` and
`field.size` references survived inside the f-string. **The tests caught it in one run**,
which is the whole argument for having 23 tests on a PDF writer.

**F841 — three dead variables**, one of them mine: `by_id` in `beir.py`, built and never
used. Removed.

**E741 — `any(l.strip() for l in buf)`**, where `l` reads as `1`. Renamed to `row`.

## What the tools did not find

| class of bug | why the linters miss it |
|---|---|
| a wrong number in a default | `max_pages: 40` and `max_pages: 4` are both valid |
| a gate applied to the wrong path | wave 116's floor bug — it *worked*, on the wrong input |
| an idempotent-looking function that is not | wave 110's `Index.build()` |
| a test that measures nothing | wave 106's first-word probe |
| a corpus that cannot exercise the code | waves 91 and 119 |

**Every one of those was found by a measurement, not a linter.** The linters found the bug
that no measurement would have — a config key that is valid Python and silently wrong.

**Both are needed, and they find different things.**

## Checklist

- [x] **`DEFAULTS` duplicate keys fixed** — all eight harvest settings restored (tested)
- [x] a test that walks the AST for duplicate keys, so it cannot recur (tested)
- [x] the restored values are asserted, not just the keys (tested)
- [x] the optional seams are still off by default (tested)
- [x] the shadowed import fixed, and the nine tests it broke recorded
- [x] the dead variables and the ambiguous `l` fixed
- [x] **what the linters cannot find**, listed with the waves that found each by measurement
