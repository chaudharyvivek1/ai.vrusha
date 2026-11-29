# V4 Part 58 — the scope of the identifier bonus, measured

**Wave 132 · `vrusha/eval_sets/identifiers.py`, `tests/test_identifier_set.py`**

## What this wave set out to do

Wave 131 proved the identifier bonus works: **0.117 → 0.195, b = 3, c = 34, p < 0.0001** — on a
set built from **this project's own documentation**. Its closing limit:

> *A set built from these documents rewards a bonus tuned on these documents. **A second corpus
> would be the test.***

**This wave ran that test, and the answer is more interesting than yes or no.**

## The test

The builder was generalised to plain text — markdown headings when present, **the first line
otherwise** — so the same instrument could run on the other corpora.

```
docs                          items: 400
examples/corpora/wiki-companies   items: 0
examples/corpora/bbc-news         items: 0
```

**Zero.** Not a bug: those corpora have nothing for it to find.

## Why, in one measurement

| corpus | sentences | with an identifier | share |
|---|---|---|---|
| **docs (documentation)** | 1,251 | 486 | **38.8%** |
| wiki-companies | 2,657 | **2** | **0.1%** |
| bbc-news | 289 | **2** | 0.7% |
| arxiv-abstracts | 194 | **1** | 0.5% |

**And the five matches in natural prose are domain names** — `nearbuy.com`, `fbi.gov`,
`github.com` — not settings. The pattern is working; the prose simply has no settings in it.

## What this means for wave 131's result

**The bonus is scoped to documentation-shaped text, and the scope is now measured:**

- **In documentation**, 38.8% of sentences carry an identifier, so preferring them moves the
  answer selection. That is where p < 0.0001 came from.
- **In natural prose**, 0.1% do, so the bonus fires on almost nothing. It is **inert** —
  neither helpful nor harmful.

**Wave 131's claim stands, with a boundary.** It is not "the identifier bonus improves
answers"; it is **"the identifier bonus improves answers when the corpus names settings,
flags and literals"** — which documentation does and Wikipedia does not.

**A benchmark's result is only as wide as its corpus.** This wave drew the edge of that width
rather than leaving it to be assumed.

## What a generalisation test would need

| to test | what it needs |
|---|---|
| a bonus for **natural prose** | a different signal — proper nouns, dates, quantities — not identifiers |
| the identifier bonus on another **documentation** corpus | a second project's docs, which this sandbox cannot fetch |
| whether the bonus hurts a mixed corpus | a corpus with sparse identifiers; **the 0.1% figure says it would be near-inert** |

## What this does not do

| limitation | why |
|---|---|
| prove the bonus is inert on all prose | 0.1% is small, not zero |
| test another documentation corpus | not reachable here |
| justify a prose-oriented bonus | a different signal, a different part |

## Checklist

- [x] the builder generalised to plain text, with a stated fallback (tested)
- [x] **it yields 0 items on natural prose** — measured, not a defect (tested)
- [x] **identifier density measured across four corpora**: 38.8% documentation, 0.1% Wikipedia
- [x] the five natural-prose matches inspected — **all domain names, not settings**
- [x] **wave 131's result re-stated with its boundary**: documentation-shaped text
- [x] the test a real generalisation would need, named
