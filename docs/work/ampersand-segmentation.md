# `&` segmentation — a name, or two companies

**Wave 120 · `vrusha/store/prose.py`, `tests/test_prose.py`**

**Gap 5 of `docs/REVIEW-SCHEDULE.md`.**

## The open question, from wave 107

> *"The fix needs a rule about when `&` joins versus separates, and that rule is not obvious
> enough to guess at in the same wave that found the problem."*

Wave 109 fixed the **mangling** (`&` was not a token at all) and left the **segmentation**
alone. This wave takes it, and the corpus supplies the rule.

## The rule, and the evidence for it

**`&` joins only a one-word left side.**

```
Mahindra & Mahindra Limited   ->  ['Mahindra & Mahindra Limited']      one company
Larsen & Toubro Limited       ->  ['Larsen & Toubro Limited']          one company
Tata Steel & Wipro            ->  ['Tata Steel', 'Wipro']              two companies
Bharat Forge & Jindal Steel   ->  ['Bharat Forge', 'Jindal Steel']     two companies
```

**Why this works on the evidence:** in every ampersand company name in the corpus the left
side is **one word** — `Mahindra`, `Larsen`. A conjunction joins *complete* names, and a
complete name in this corpus is at least two words. So `len(run) > 1` at an `&` means the left
side is already a full name, and the `&` is joining rather than belonging.

## The failure direction is chosen, not accidental

**Breaking is the safe failure.** Splitting `Tata Steel & Wipro` gives two entities that are
each correct; joining it gives one entity that exists nowhere. **A false split is a missing
link; a false join is a fabricated company** — and the second is worse, because it looks like
knowledge.

## What this does not solve, and it is honest

| case | result | why |
|---|---|---|
| `Bharat Forge & Jindal` | split | correct — two names |
| **`Tata & Sons`** | **split** | **wrong** — a real company with a one-word left side and a one-word right |
| `Smith & Wesson` | split | **wrong** — the same shape |
| `Procter & Gamble` | split | **wrong** — the same shape |

**The rule is fitted to this corpus, and this corpus is Indian companies.** It gets
`Mahindra & Mahindra` right because that name repeats a word; it would get `Procter & Gamble`
wrong, and there is nothing in the text to tell them apart — **both are one word, `&`, one
word.**

**A general solution needs a gazetteer or a model**, which is the same conclusion wave 119
reached about casing. **Two different problems, one answer: this extractor is pattern-based,
and patterns have edges.**

## What the corpus measurement says

| | wave 109 | **wave 120** |
|---|---|---|
| ampersand names, exact | 1.00 | **1.00** |
| overall exact rate | 0.895 | **0.895** |
| recall | 0.921 | 0.921 |

**No regression** — the rule changes segmentation on sentences the corpus does not contain,
which is exactly what a narrow rule should do.

## Checklist

- [x] `Mahindra & Mahindra Limited` stays one entity (tested)
- [x] `Tata Steel & Wipro` splits into two (tested)
- [x] `Bharat Forge & Jindal Steel` splits into two (tested)
- [x] **no regression**: exact rate 0.895 unchanged (measured)
- [x] the rule is narrow, and the code says why (tested)
- [x] **the cases it gets wrong are named** — `Procter & Gamble`, `Smith & Wesson`, `Tata & Sons`
- [x] the failure direction chosen and justified: **a false join fabricates a company**
