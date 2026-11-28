# Conflict detection — reporting, not resolving

**Wave 76 · `vrusha/store/evidence.py`, `bench/registry.py`, `tests/test_evidence.py`**

## What it does

The aggregator merges **identical** claims. It said nothing when two sources
**disagree**, which is the more dangerous case: `revenue of 100` and `revenue of 200`
sat side by side in a brief with no mark on either.

Two rules, both narrow:

| rule | example |
|---|---|
| **disjoint numbers** for one subject | `revenue of 100` against `revenue of 200` |
| **a negation on one side only** | `X is a subsidiary of Y` against `X is not a subsidiary of Y` |

`brief()` now renders the evidence and then a warning block listing every conflict
with both sides.

## It reports; it does not resolve

Both facts survive the merge, and neither is marked wrong. **Choosing which of two
sources to believe is a policy nobody has written yet**, and a wrong automatic choice
is worse than a visible one — a reader who sees `conflicts (1)` can go and check; a
reader who sees one confident line cannot.

## Two bugs the tests found, both in the subject key

**1. A date added a number, and the rule called it a contradiction.**

```
"Infosys reported revenue of 100."  vs  "Infosys reported revenue of 100 in 2020."
  -> flagged as "different numbers"   ← wrong
```

Fixed by requiring the number sets to be **disjoint**, not merely different: the pair
shares `100`, and a year is not a contradiction.

**2. The words that make a conflict split the subject, so the conflict was missed.**

```
"Wipro is a subsidiary of Tata."      -> subject key "wipro is a"
"Wipro is not a subsidiary of Tata."  -> subject key "wipro is not"
  -> two subjects, no conflict        ← wrong
```

Numbers and negations are now stripped from the subject key before it is taken. That
is the same class of bug twice in one function: **the feature's own trigger words
leaking into the key that decides whether to compare.**

## The benchmark

```
findings=60  facts=12  merged=48
merge_ms=0.30  render_ms=0.05  conflict_ms=0.87  brief_chars=628
```

Conflict detection costs **0.87 ms** for 12 facts — under a millisecond, against a
10.66 ms retrieval. It is affordable on every brief.

## What it cannot do

| case | why it slips |
|---|---|
| two facts that differ in wording, not numbers | no number and no negation to compare |
| a wrong fact with no competing fact | nothing to conflict with |
| a contradiction under a different subject key | `Infosys` and `Infosys Ltd` are two subjects |
| "revenue rose 10%" against "revenue fell 10%" | the numbers match; the verb is the contradiction |

The last one is the honest limit: **it compares numbers and negations, not meaning.**

## Checklist

- [x] disjoint numbers conflict (tested)
- [x] a negation on one side conflicts (tested)
- [x] the same number does not conflict (tested — the date bug)
- [x] different subjects do not conflict (tested)
- [x] a conflict keeps both sources (tested)
- [x] a conflict is reported, not resolved — both facts survive (tested)
- [x] the brief warns, and stays plain when evidence agrees (tested)
- [x] benchmarked: 0.87 ms for 12 facts
- [ ] verb-level contradiction ("rose" against "fell")
