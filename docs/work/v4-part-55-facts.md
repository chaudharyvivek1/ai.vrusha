# V4 Part 55 — a checkable answer set, and the 9 items that were wrong

**Wave 129 · `vrusha/eval_sets/answers.py`, `bench/registry.py`, `tests/test_answer_facts.py`**

## The problem this fixes

Waves 124–128 measured answer accuracy at **0.250** with a **keyword** check, and wave 128
closed with the honest limit:

> *A paired test raises the power of a measure; it does not improve the measure. A significant
> result on a keyword check is still a result about keywords.*

**This set replaces the keywords with facts**, and the difference is not in the scoring code —
it is in **what each item asks for**:

| | keyword set | **fact set** |
|---|---|---|
| what is required | 1–2 words the question expects | **a string a correct answer must contain** |
| example | `rate`, `limit` | `http.rate_per_host` |
| why it is required | not stated | **stated per item** |

## The measurement

| set | accuracy |
|---|---|
| keyword set (waves 124–128) | 0.250 |
| **fact set** | **0.467** |

**The keyword check was understating the system by nearly half.** Wave 52's first explanation
— *"a correct answer could say 'throttled per host' and score zero on a keyword check"* — was
right, and this is the number that shows it.

## The 9 items that were wrong

**The first version of this set had 9 of 15 facts that were not in the document at all.**

```
how do I stop the crawler from hammering    OPERATIONS.md   FACT NOT IN DOC
what stops a page with no licence…          OPERATIONS.md   FACT NOT IN DOC
how many tests does the suite run           README.md       FACT NOT IN DOC
how are formulas treated…                   part-8-formula.md  DOC NOT FOUND
…
```

**I wrote them from memory of what the documents say.** `rate limit` is the right *idea*; the
document says `http.rate_per_host`. `23` for compaction lives in a work log, not in
`OPERATIONS.md`.

**An item whose target does not exist measures nothing** — and the score it produces is worse
than no score, because it looks like a measurement. This is wave 106's lesson inverted: there
the probe was *always true*; here it was **never present**.

**The fix is a test, not care:**

```python
def test_every_fact_is_present_in_its_own_document():
    for item in facts.ITEMS:
        assert item.fact.lower() in corpus[item.document].lower()
```

**That test would have caught all nine on the first run**, and it is the guard that makes the
set usable by anyone but me.

## What the corrected set says

**7 of 15 correct (0.467)**, and the misses are informative:

```
how do I stop the crawler from hammering    missing 'http.rate_per_host'
how are redirects limited                   missing 'http.max_redirects'
what must a script have before it will run  missing 'allow-scripts'
```

**The failures are all *named settings and flags*.** The system finds the passage that explains
the concept and does not surface the identifier a reader would actually need. **That is a
sharper diagnosis than "the answers are wrong"** — and it comes from a set where every fact is
verified to exist.

## What this does not do

| limitation | why |
|---|---|
| judge a paraphrase | a fact is still a string; "per-host throttling" fails it |
| cover the whole system | 15 items, all about the harvest and address layers |
| replace human labels | still automatic |
| prove 0.467 is "the" accuracy | it is the accuracy **on this set**, with its own bias toward named settings |

**The bias is stated because it is real:** every fact here is a *name* or a *number*, which are
easy to check and easy to miss. A set of 300 such items would be a fair benchmark; 15 is a
demonstration that the method works.

## Checklist

- [x] **15 items, each naming a fact and why it is required** (tested)
- [x] **every fact verified present in its own document** (tested) — the guard for the 9 errors
- [x] **no fact is a word the question already contains** (tested)
- [x] measured: **0.467** against the keyword set's 0.250
- [x] the 9 wrong items recorded, with the reason they were wrong
- [x] the misses interpreted: **named settings and flags**, not concepts
- [x] the set's own bias toward names and numbers stated
