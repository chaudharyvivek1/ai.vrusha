# V4 Part 61 — the prediction failed, and that is the result

**Wave 135 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_year_bonus.py`**

## The prediction, from wave 60

> *`has_year` fires on **49.9%** of Wikipedia sentences — almost exactly the identifier signal's
> **45%** on documentation, which worked. **So the rule predicts: a year bonus should produce a
> significant effect on the Wikipedia corpus.***
>
> *If the year bonus does not work at 49.9%, **the rule is wrong** and the density is not what
> makes a signal rank.*

## The test

| year bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.100** | — | — | — |
| 0.5 | 0.125 | 16 | 26 | **0.16** |
| 1.0 | 0.128 | 18 | 29 | 0.14 |
| 2.0 | 0.130 | 18 | 30 | 0.11 |

**Not significant at any weight.**

## The rule was wrong

**Wave 59's rule — "a bonus helps when it fires on a minority of candidates" — is falsified as
stated.**

The year bonus fires on **49.9%**, inside the band, and moves accuracy **0.100 → 0.130** with
**30 questions fixed against 18 broken** — a real trend in the right direction, and **not enough
evidence at 400 items**.

**The falsification is the point.** Wave 60 committed to both outcomes in writing, before the
test. **A prediction that is only reported when it comes true is not a prediction.**

## What actually distinguishes the two signals

| | identifier (works) | year (does not) |
|---|---|---|
| density on its corpus | 45% | **49.9%** |
| **does the question ask for it?** | **yes** — "what setting controls X" | **no** — "what does the article say about X" |
| effect | **p < 0.0001** | p = 0.16 |

**The questions in the identifier set ask for a setting.** The bonus surfaces exactly what the
question wants. **The prose set's questions do not ask for a year** — the facts are a mix of
numbers and proper nouns, and a year is one arbitrary slice of them.

## The corrected rule

> **Density is necessary but not sufficient.** A signal must fire on a minority of candidates
> **and** be the thing the question asks for. Density tells you whether a signal *can* rank;
> it cannot tell you whether ranking by it is *right*.

**The first half is measurable before building** — wave 60's table does it in one pass.
**The second half is not**: it depends on the questions, and the only way to know is to test.

**That is why wave 60's prediction was worth making and worth losing.** It separated the two
conditions by holding one fixed.

## What this does not do

| limitation | why |
|---|---|
| show the year bonus is *useless* | 30 fixed against 18 broken is a trend, not a null |
| find a prose signal that works | it needs one the questions ask for |
| rescue the rule | it is falsified as stated; the refinement is a hypothesis, not a measurement |

**The first row matters.** p = 0.16 with 30 improvements is **not evidence of absence** — it is
absence of evidence at this sample size. **A 2,000-item set could settle it**, and wave 53's
arithmetic says what that costs.

## Checklist

- [x] **the prediction tested exactly as written** (tested)
- [x] **it failed: p = 0.16, not significant at any weight** (tested)
- [x] the bonus **off by default**, with the numbers in the config comment (tested)
- [x] **the falsification recorded in the code itself**, not only in a work log (tested)
- [x] the density re-measured at 49.9% so the test is on the same footing as the prediction (tested)
- [x] **what distinguishes the two signals** — the question asks for one and not the other
- [x] the corrected rule stated as **necessary but not sufficient**, and as a hypothesis
- [x] **the difference between "no effect" and "no evidence"** stated, with 30 fixed against 18
