# V4 Part 57 — a 400-item set, and the first default earned by evidence

**Wave 131 · `vrusha/eval_sets/identifiers.py`, `vrusha/config.py`,
`tests/test_identifier_set.py`**

## The problem with the hand-written set

| wave | what happened |
|---|---|
| 129 | hand-wrote **15 items**; **9 named a fact that was not in the document** |
| 130 | found a change with `b = 0` on those 15 — and **could not confirm it** (p = 1.00) |
| 53 | computed that **302 questions** are needed to resolve ±10 points |

**The way out is not more care — it is construction.**

## The set

**Every item is extracted from a document**: a heading plus an identifier found under it.

```
question   what does the documentation say about domains?
fact       vrusha/store/address.py
```

**The `fact` is in the document by definition**, because it was cut from it. There is nothing to
mis-remember, and the guard test cannot fail — which is the point.

**400 items**, built deterministically from `docs/`.

**The question never contains the identifier** — asserted, because a question holding its own
answer measures an echo.

## The measurement, and it is decisive

| identifier bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.117** | — | — | — |
| **0.5** | **0.195** | **3** | **34** | **< 0.0001** |
| 1.0 | 0.195 | 4 | 35 | < 0.0001 |
| 2.0 | 0.195 | 4 | 35 | < 0.0001 |

**34 questions fixed, 3 broken, on paired data. p < 0.0001.**

**This is the first result in ten parts that is statistically significant.** Every earlier
comparison was a coin flip or a null; this one is an effect.

## What it means, and what it does not

**The identifier bonus is now on by default at 0.5** — the first default in this series earned
by evidence rather than reasoning.

**But the baseline is 0.117 on this set, against 0.667 on the hand-written 15.** The two numbers
measure different things:

| set | accuracy | what it asks |
|---|---|---|
| hand-written (15) | 0.667 | can the system answer a *well-posed* question |
| **mechanical (400)** | **0.117** | can it surface the *specific identifier* a section names |

**The mechanical questions are vague** — *"what does the documentation say about domains?"* could
be answered by any of forty passages. **That is why the absolute number is low, and it is also
why the relative comparison is clean:** every item is equally vague, so the only thing that
differs between the two runs is the bonus.

## What this does not do

| limitation | why |
|---|---|
| measure answer *quality* | it measures identifier recovery; a good paraphrase scores zero |
| replace the hand-written set | 15 well-posed questions and 400 vague ones answer different questions |
| prove the bonus helps a *different* corpus | built from this documentation, for this documentation |
| settle 0.195 as "the accuracy" | it is the accuracy **on a deliberately vague set** |

**The third row is the honest limit.** A set built from these documents rewards a bonus tuned
on these documents. **A second corpus would be the test, and it is not in this wave.**

## Checklist

- [x] **400 items, every fact cut from the text** (tested)
- [x] every fact present in its own document **by construction** (tested)
- [x] no question contains its own answer (tested)
- [x] the build is deterministic (tested)
- [x] the bias — **identifier recovery only** — stated in the module (tested)
- [x] **the bonus measured decisively: 0.117 → 0.195, b=3, c=34, p<0.0001**
- [x] **turned on by default**, with the numbers in the config comment
- [x] the two sets' different questions distinguished, so 0.117 does not read as a regression
