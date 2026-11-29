# The `&` fix — 0.763 → 0.895 exact

**Wave 109 · `vrusha/store/prose.py`, `vrusha/eval_sets/names.py`, `tests/test_names.py`**

## What wave 107 measured, and what this wave did

| | wave 107 | **wave 109** |
|---|---|---|
| **ampersand names, exact** | **0.00** | **1.00** |
| long names, exact | 0.68 | **0.82** |
| **overall exact rate** | **0.763** | **0.895** |
| recall (containment) | 0.921 | 0.921 |

```
Mahindra & Mahindra Limited (M&M)  ->  Mahindra Mahindra Limited M M      (before)
Mahindra & Mahindra Limited (M&M)  ->  Mahindra & Mahindra Limited        (after)
```

## Two fixes, and the first is one line

### 1. `&` was not a token

```python
_WORD = re.compile(r"[A-Za-z...][A-Za-z...'-]*")      # `&` is not in this
_WORD = re.compile(r"&|[A-Za-z...][A-Za-z...'-]*")    # now it is
```

The tokenizer never produced `&`, so `Mahindra & Mahindra` tokenised as
`Mahindra Mahindra` — **the character was invisible to the whole extractor**, not dropped
by the connector rule as wave 107 assumed. `_clean()` also had to stop stripping it.

**Wave 107's diagnosis was wrong in its mechanism and right in its finding.** It said *"`&`
is a connector, so the run continues past it and the connector is dropped"*. The run did
continue, but `&` was never a token to drop. **The measurement was right; the explanation
was a guess**, and the fix only worked because the guess was re-checked against the
tokenizer.

### 2. A parenthesis ended a name — but only after the fact

```
Mahindra & Mahindra Limited (M&M)  ->  Mahindra & Mahindra Limited M
```

The run continued past `Limited` into `(M&M)` and kept the first `M`. Fixed by ending a run
when `(` appears in the gap between tokens.

**This was invisible until fix 1 landed.** Before it, the name was mangled earlier and the
parenthetical was never reached — **one bug hiding another**, which is why the second fix
only appeared after the first measurement moved.

## What the fix deliberately does not do

**`Tata Steel & Wipro reported` still becomes one run.** `&` joins on both sides because the
rule has no way to tell a company name from a conjunction, and wave 107 predicted that:

> *"The fix needs a rule about when `&` joins versus separates, and that rule is not obvious
> enough to guess at in the same wave that found the problem."*

This wave fixed the **mangling** and left the **segmentation** alone — the two are separable,
and only one had a measured cost. A test asserts the ampersand names are exact; no test
claims `&` now segments correctly.

## The measurement bug found while fixing

The first re-measurement still read `0.00`, because `names.evaluate()` **broke at the first
entity containing all the tokens**:

```
"Mahindra Holdings Limited"  <- contains `mahindra` and `limited`, appears first
"Mahindra & Mahindra Limited" <- the right answer, never reached
```

Fixed by scanning **every** entity and preferring an exact match. **The third time in this
programme that a measurement broke at its first match** — waves 106 and 107 were the other
two.

## Checklist

- [x] **ampersand names exact 0.00 → 1.00** (tested, both directions)
- [x] **overall exact 0.763 → 0.895** (tested, pinned at ≥ 0.85)
- [x] recall unchanged at 0.921 — nothing was lost
- [x] `&` is a token and `_clean` keeps it (tested via the names)
- [x] a parenthesis ends a run (tested via the names)
- [x] the two pinned tests flipped — a pin that never fails is not a pin
- [x] **the segmentation question left open, and why**
- [x] wave 107's wrong mechanism recorded
