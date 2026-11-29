# Part 79 — the fact set grows to 45, and a guard that counted decimals as identifiers

**Wave 169 · `vrusha/eval_sets/answers.py`, `tests/test_answer_facts.py`**

## PLAN-V5 Part 79: 31 → 86 items, so the interval reaches ±0.10

**Progress: 31 → 45.**

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | 0.733 | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| **wave 169** | **45** | **0.578** | **[0.433, 0.710]** | **0.277** |

**The interval narrowed by 0.042. Part 79 needs 86 items for ±0.10; this is 45.**

## The accuracy fell again, for the same reason as last time

**0.645 → 0.578.** The new items are from `ANN.md`, `BENCHMARKS.md` and `ANSWER-SELECTION.md` — harder
documents than `ADDRESS.md`, where the first items came from.

**This is the third time a bigger set produced a lower number** (waves 55, 146, now 169), and it is the
same lesson each time: **the first sample of any set is biased high**, because the items that get
written first are the ones that come to mind most easily — and those are the easiest.

## Two guards fired, and one of them was wrong

### The fact-exists guard caught three items

`test_every_fact_is_present_in_its_own_document` refused `refuses`, `what this does not measure` and
`selection loss` — **none of which appear in the document I named.** **The same guard that caught nine
items in wave 129 caught three more here.** It works.

### The minority guard counted decimals as identifiers

`test_the_identifier_facts_are_a_minority_of_the_set` failed at **23 of 45**. But the heuristic was:

```python
"." in item.fact        # <- `0.675` has a dot, and it is a number
```

**A decimal is not an identifier.** `0.675` contains a dot and is a number; `ann.mode` contains a dot
and is a setting. **The difference is whether there is a letter after it.**

**Fixed:**

```python
return any(ch.isalpha() for ch in fact) and "." in fact
```

**The guard was right to fire** — the set genuinely had drifted toward identifiers — **but it was also
counting three numeric facts as identifiers, which made the drift look worse than it was.** Both were
true at once, which is why the fix was to the heuristic *and* to the item mix.

## What this does not do

| limitation | why |
|---|---|
| reach ±0.10 | 45 items gives ±0.14; Part 79 needs 86 |
| make the check less weak | still a string match; a paraphrase still fails |
| remove the identifier bias | 20 of 45 are still identifier-like — under half, by the fixed rule |
| measure the bonus on the grown set | not re-run here |

**The fourth row matters**: waves 147 and 148 re-measured the bonuses after the set grew. **This wave
did not**, and a later one should.

## Checklist

- [x] **31 → 45 items**, every new fact verified in its own document
- [x] **interval 0.319 → 0.277** — progress toward Part 79's ±0.10
- [x] **the accuracy fall recorded and explained**: harder documents, third time this pattern appears
- [x] **the fact-exists guard caught three items** — the same guard as wave 129
- [x] **a real bug in the minority guard fixed**: a decimal is not an identifier
- [x] **the remaining gap named**: 45 of 86, and the bonuses not re-measured
