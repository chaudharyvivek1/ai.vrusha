# A 400-item set, and the first significant result

**Benchmark:** `identifier_set` · **measures:** can the answer surface the identifier a section
names · **run:** 2026-11-29

## Why this set exists

Wave 129 hand-wrote 15 items and **9 named a fact that was not in the document**. Wave 130 found
a change with `b = 0` on those 15 and **could not confirm it** (p = 1.00). Wave 53 computed that
**302 questions** are needed to resolve +-10 points.

**The way out is not more care -- it is construction.** Every item is **extracted**: a heading
plus an identifier found under it, so the `fact` is in the document by definition.

```
question   what does the documentation say about domains?
fact       vrusha/store/address.py
```

**400 items**, deterministic, and the question never contains its own answer.

## The measurement

| identifier bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.117** | -- | -- | -- |
| **0.5** | **0.195** | **3** | **34** | **< 0.0001** |
| 1.0 | 0.195 | 4 | 35 | < 0.0001 |
| 2.0 | 0.195 | 4 | 35 | < 0.0001 |

**34 questions fixed, 3 broken, on paired data. p < 0.0001.**

**The first statistically significant result in ten parts.** Every earlier comparison was a coin
flip or a null; this one is an effect. **The identifier bonus is on by default at 0.5.**

## Why the absolute number is low and the comparison is still clean

The baseline is **0.117 here against 0.667** on the hand-written 15. The two measure different
things:

| set | accuracy | what it asks |
|---|---|---|
| hand-written (15) | 0.667 | can the system answer a *well-posed* question |
| **mechanical (400)** | **0.117** | can it surface the *specific identifier* a section names |

**The mechanical questions are vague** -- "what does the documentation say about domains?" could
be answered by any of forty passages. **That is why the absolute number is low, and also why the
relative comparison is clean:** every item is equally vague, so the only thing that differs
between the two runs is the bonus.

## Wave 132: the scope, measured

Wave 131's result was measured on this project's own documentation. The second-corpus test was
run, and the answer is a boundary rather than a yes:

```
docs                          items: 400
examples/corpora/wiki-companies   items: 0
examples/corpora/bbc-news         items: 0
```

| corpus | sentences | with an identifier | share |
|---|---|---|---|
| **docs (documentation)** | 1,251 | 486 | **38.8%** |
| wiki-companies | 2,657 | **2** | **0.1%** |
| bbc-news | 289 | **2** | 0.7% |
| arxiv-abstracts | 194 | **1** | 0.5% |

**The five natural-prose matches are domain names** (`nearbuy.com`, `fbi.gov`, `github.com`),
not settings.

**So the claim is not "the identifier bonus improves answers" -- it is "the identifier bonus
improves answers when the corpus names settings, flags and literals".** In documentation that is
38.8% of sentences; in Wikipedia it is 0.1%, where the bonus is **inert -- neither helpful nor
harmful**.

**A benchmark's result is only as wide as its corpus.** This draws the edge of that width rather
than leaving it to be assumed.

## What this does not measure

Answer *quality* (a good paraphrase scores zero) - the hand-written set (different question) - a
different corpus (**a set built from these documents rewards a bonus tuned on these documents**).
