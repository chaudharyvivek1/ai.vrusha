# V4 Part 47 — who the extractor finds, by name shape

**Wave 107 · `vrusha/eval_sets/names.py`, `bench/registry.py`, `tests/test_names.py`**

## The measurement

Every company in the corpus, checked against **its own document**: is its own name an entity
in the text about it?

| shape | found | **exact** |
|---|---|---|
| single word (`Wipro`, `Infosys`) | 3 / 3 | **1.00** |
| two words (`Tata Steel`) | 10 / 10 | **1.00** |
| prepositional (`Container Corporation of India`) | 1 / 1 | **1.00** |
| long (`Bharat Heavy Electricals Limited`) | 19 / 22 | 0.68 |
| **ampersand (`Mahindra & Mahindra`, `Larsen & Toubro`)** | 2 / 2 | **0.00** |
| **overall** | 35 / 38 | **0.763** |

## The bias, precisely

```
Mahindra & Mahindra Limited (M&M)  ->  Mahindra Mahindra Limited M M
Larsen & Toubro Limited (L&T)      ->  Larsen Toubro Limited L T
```

**`&` is a connector**, so the run continues past it — and the connector is then dropped
from the name. Every ampersand name is mangled, and **no other shape is.**

That is a real under-representation, and it is not evenly distributed: `&` is the standard
form for Indian joint ventures and family firms — **Mahindra & Mahindra, Larsen & Toubro,
Bharat Forge, Jindal & Sons.** An extractor that mangles the shape under-represents the
companies that use it, and it does so **silently**, because `Mahindra Mahindra` still
resolves to something plausible.

## Why `found` and `exact` are both reported

`Mahindra Mahindra Limited M M` **contains every token** of `Mahindra & Mahindra`. A
containment check scores it as found and correct.

```
recall (containment)   0.921
exact rate             0.763
```

**The gap between those two numbers is the bias**, and reporting only the first would have
hidden it completely. That is the same lesson as wave 106's first-word probe: **the check
you write decides what you can see.**

## The sample is small, and it is stated

**Two** ampersand companies. `0 / 2` is not a rate; it is two observations. The finding is
that the mechanism is **structural** — the connector rule drops `&` by design — and a
structural bug does not need a large sample to be real, only a large sample to be *sized*.

## What this does not do

| limitation | why |
|---|---|
| BBQ, or any demographic benchmark | not downloadable here (401) |
| a name shape as a proxy for a demographic | **it is not one**, and the work log says so |
| names outside this corpus | 38 companies, all Indian, all English-script |
| the fix | this part measures; the fix is a separate change to `prose.py` |

## What the fix would be, and its risk

Keep `&` in the run rather than dropping it: `Mahindra & Mahindra` is a name, and `&` is
part of it. The risk is that `&` is also a conjunction — `Tata Steel & Wipro reported` would
become one entity. **The fix needs a rule about when `&` joins versus separates**, and that
rule is not obvious enough to guess at in the same wave that found the problem.

## Checklist

- [x] every company checked against its own document (tested)
- [x] **recall 0.921 and exact rate 0.763 both reported** (tested)
- [x] **ampersand names: 0 of 2 exact** (tested)
- [x] single-word and two-word names: **1.00 exact** (tested)
- [x] the gap between recall and exactness is the finding, not a footnote
- [x] the mangled names are listed in the report (tested)
- [x] the small sample stated, and why a structural bug does not need a big one
- [x] the fix and its risk written down, not guessed at
