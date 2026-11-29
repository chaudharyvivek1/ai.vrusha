# V4 Part 53 — the benchmark could not see the differences it was measuring

**Wave 127 · `vrusha/evaluate.py`, `tests/test_benchmark_noise.py`**

## What waves 51 and 52 did

| wave | change | accuracy |
|---|---|---|
| 49 | (baseline) | 0.250 |
| 51 | cosine instead of word overlap | 0.250 |
| 52 | window of 3 sentences | 0.275 |
| 52 | window of 2 sentences | 0.200 |

**Three of those were treated as different numbers.** This wave shows they are the same number.

## The interval

A **bootstrap over the 40 questions** — resample them with replacement, recompute the accuracy,
read the middle 95%:

| accuracy | 95% interval | width |
|---|---|---|
| 0.250 | **[0.125, 0.400]** | **0.275** |
| 0.275 | **[0.150, 0.425]** | **0.275** |

**The interval is 0.275 wide. The differences being chased were 0.025 — eleven times smaller.**

## What that means, stated plainly

**Waves 51 and 52 measured noise.** Not because the code was wrong, but because the instrument
could not see the difference:

- 0.250 against 0.275 is **one question out of forty**, and the interval for either spans
  fifteen to seventeen questions.
- 0.200 against 0.250 is **two questions**, and is **inside** the same interval.
- **A "win" and a "loss" of this size are the same measurement.**

**The honest conclusion is not that the levers failed — it is that the benchmark was never able
to tell whether they worked.**

## How many questions it would take

**An interval shrinks as the square root of the sample size**, so shrinking it by a factor `k`
costs `k²` times the questions:

| to resolve | questions needed | the set has |
|---|---|---|
| **± 10 points** | **302** | 40 |
| **± 5 points** | **1,210** | 40 |

**The set is off by a factor of 30** for the differences it was being used to compare.

## Why this is the most useful part of the series

**Four parts produced no improvement, and this one explains why the four could not have.**
It also says exactly what would be needed: **302 questions to see a ten-point difference.**

**And it changes what a future change must report.** An accuracy without an interval invites
exactly the mistake waves 51 and 52 made — so the interval is now part of the report:

```
accuracy 0.250  interval [0.125, 0.400]  resolvable 0.275  needs 1210 questions for ±5pts
```

## What this does not do

| limitation | why |
|---|---|
| grow the set to 302 questions | needs human-written questions and keywords; a mechanical set measures retrieval, not answers |
| a paired test instead of a bootstrap | **the right next step**: the same 40 questions under two configurations can be compared question by question, which is far more sensitive than two independent intervals |
| fix the keyword check | a separate problem — it may be understating a working system |

**The paired test is the important line.** Two configurations on the *same* questions are
**paired data**, and comparing them question-by-question (McNemar's test) is sensitive to
differences a bootstrap of each separately cannot see. **That is the correct instrument, and
it costs nothing** — the outcomes are already recorded per question.

## Checklist

- [x] **the 95% interval measured** — 0.275 wide on 40 questions (tested)
- [x] **0.250 and 0.275 shown to be indistinguishable** (tested)
- [x] the questions needed for ±5 and ±10 points computed (tested) — **1,210 and 302**
- [x] the interval added to the report, so an accuracy never travels alone (tested)
- [x] **the retroactive conclusion stated**: waves 51–52 measured noise, and the levers were
      never refuted
- [x] the **paired test** named as the correct next instrument, and why it is free
