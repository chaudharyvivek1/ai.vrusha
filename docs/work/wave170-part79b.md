# Part 79 (cont.) — 57 items, and the number that keeps falling

**Wave 170 · `vrusha/eval_sets/answers.py`**

## The set, growing

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| **wave 170** | **57** | **0.509** | **[0.383, 0.634]** | **0.251** |

**Part 79 needs 86 for ±0.10. This is 57.**

## The number falls every time the set grows, and it has not stopped falling

```
15 items   0.733
31 items   0.645
45 items   0.578
57 items   0.509
```

**Four samples, four drops, no sign of levelling off.**

**That is not noise — it is a systematic bias, and it has a name: the items written first are the
easiest.** They are the ones that come to mind, which means the ones a person already knows the system
answers. **Every item added afterwards is drawn from the harder remainder.**

## What that says about the headline number

**`0.733` led the README for over a hundred waves.** It was the *first* fifteen items, measured before
anyone had written a hard one.

**The set is converging somewhere near 0.5, and no sample so far has been big enough to say where.**

| what was claimed | what the evidence now supports |
|---|---|
| "0.733 on verified facts" | **somewhere between 0.38 and 0.63 at n = 57** |
| the interval was ±0.2 | **it is now ±0.13, and the point estimate fell 0.22** |

**The 0.733 was never wrong as a measurement of those fifteen items. It was wrong as a measurement of
the system** — and the difference is exactly what an interval is for.

## What this does not do

| limitation | why |
|---|---|
| find where it converges | 57 of 86; the next 29 could drop it again |
| prove the items are unbiased | they are still written by one author from one corpus |
| explain why 0.509 | the misses are still identifier-omission and paraphrase |
| reach ±0.10 | 0.251 wide against a target of 0.20 |

**The first row is the honest one: this wave cannot say where the number stops.** It can only say it
has not stopped yet.

## Checklist

- [x] **45 → 57 items**, every fact verified in its own document
- [x] **interval 0.277 → 0.251**
- [x] **four samples, four drops, recorded as a trend** — 0.733 → 0.645 → 0.578 → 0.509
- [x] **the mechanism named**: the first items written are the easiest
- [x] **the headline corrected in plain words**: 0.733 was a measurement of fifteen items, not of the system
- [x] **the honest limit**: this cannot say where the number stops, only that it has not
