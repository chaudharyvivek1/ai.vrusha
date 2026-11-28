# Part 39, closed — 10,000 mutated inputs

**Wave 95 · `tests/test_fuzz.py`, `bench/registry.py`**

## What the plan asked, and what wave 64 shipped

> *"fuzzing: HTML, PDF, CSV, JSON-LD — **10,000 mutated inputs**, no unhandled exception"*

Wave 64 built a real harness with **44 cases**. The harness was right; the corpus was
1/227th of the target. This wave closes the gap.

## The generator

Ten **seed fragments** of the shapes a document actually has — a table, a script tag, a
JSON-LD block, CSV, a formula, a company sentence, PNG magic bytes, an HTML comment, a PDF
header, a `javascript:` link — and **ten mutators** applied deterministically:

| mutator | what it does |
|---|---|
| truncate | cut at a random offset |
| duplicate head | repeat the first bytes |
| drop characters | delete 30% at random |
| inject a NUL | one byte becomes `\x00` |
| repeat | 1–3 copies |
| reverse | the whole string backwards |
| shuffle | same characters, random order |
| unbalance markup | `<` becomes `<<` |
| drop a bracket | remove one `>` |
| splice | two seeds joined |

**Deterministic**, so a failure is reproducible: `random.Random(39)` and
`index % len(SEEDS)`.

## The result

```
10,000 mutations  ->  0 unhandled exceptions
```

Every payload goes through HTML extraction, the safety scanner, `neutralise()` and the
formula parser. The run takes ~40 s in the suite; the benchmark form covers **2,000**
payloads in **8.5 s** so `python -m bench.registry` stays usable.

## The test that stops the generator cheating

A mutation generator that returned its seeds unchanged would pass the 10,000-input test
and prove nothing:

```python
def test_the_mutations_are_actually_mutated():
    seeds = set(SEEDS)
    made = _mutations(200)
    assert sum(1 for item in made if item not in seeds) > 100
```

**A test that something is broken needs a test that it is being broken**, which is the
same lesson as wave 87's registry no-op.

## What this does not do

| limitation | why |
|---|---|
| real PDF streams | the seeds are headers and text, not a parsed object graph |
| coverage-guided fuzzing | the mutators are fixed, not evolved |
| concurrency | one parser call at a time |
| the OCR and browser seams | no binary to fuzz |

## Checklist

- [x] **10,000 mutated inputs, no unhandled exception** (tested)
- [x] the generator is deterministic (tested)
- [x] the generator actually mutates (tested)
- [x] ten seeds across HTML, JSON-LD, CSV, formula, prose, binary, PDF
- [x] ten mutators, applied in rotation
- [x] the benchmark form runs in under 10 s
- [x] `docs/work/README.md` updated: **40 of 40 parts now done**
