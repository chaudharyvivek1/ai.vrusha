# V4 Part 62 — the 2,000-item set, and the falsification that was itself wrong

**Wave 136 · `vrusha/eval_sets/prose_facts.py`, `vrusha/config.py`,
`vrusha/generate/compose.py`, `tests/test_year_bonus.py`**

## What wave 61 concluded, and why it was wrong

> *Wave 59's rule — "a bonus helps when it fires on a minority of candidates" — **is falsified as
> stated**. The year bonus fires on 49.9%, inside the band, and p = 0.16.*

**Wave 61 did say the honest caveat:** *"p = 0.16 with 30 improvements is not evidence of absence
— it is absence of evidence at this sample size. A 2,000-item set could settle it."*

**This wave built that set.**

## The corpus could yield 1,259 items, not 400

```
limit=400   items=400
limit=1200  items=1200
limit=2000  items=1259     <- the corpus's full yield
```

**The cap was the reason the effect was invisible.** `build()` defaulted to 400.

## The measurement, on 1,259 items

| year bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.110** | — | — | — |
| 0.5 | 0.142 | 36 | 77 | **0.0002** |
| **1.0** | **0.149** | **40** | **89** | **< 0.0001** |
| 2.0 | 0.152 | 40 | 93 | < 0.0001 |

**Significant at every weight. 89 questions fixed against 40 broken.**

## And the other direction

| corpus | year density | effect |
|---|---|---|
| **wiki-companies** | **49.9%** | **0.110 → 0.149, p < 0.0001** |
| docs | **1.1%** | 0.193 → 0.193, **b = 0, c = 0** |

**On documentation the bonus changes literally nothing** — not one answer, in either direction.
**Where the signal fires on half the sentences it ranks; where it fires on 1% it is a no-op.**

**That is wave 59's rule, confirmed in both directions, by the wave that was supposed to kill it.**

## The real lesson, and it is about null results

**Wave 61 ran a 400-item test, got p = 0.16, and concluded a rule was false.** The rule was true;
the test was too small.

> **A null result needs a power calculation before it counts as evidence.**

**The arithmetic was available and unused.** Wave 53 had already computed that 302 questions are
needed for ±10 points and 1,210 for ±5. **Wave 61 had 400.** The conclusion "the rule is wrong"
was drawn from a test that **could not have detected the effect it was looking for**.

**This is the same error as wave 52's "one question, which is not a finding" — in the opposite
direction.** There a null was correctly dismissed as noise; here a null was incorrectly promoted
to a refutation.

## The three-wave arc, which is the point

| wave | claim | status |
|---|---|---|
| 59 | a bonus helps when it fires on a minority | **holds** |
| 61 | falsified at 400 items (p = 0.16) | **wrong — underpowered** |
| 62 | confirmed at 1,259 items (p < 0.0001) | **and inert where density is 1.1%** |

**A rule that survived being doubted is worth more than one that was never tested** — but only
because the doubt was itself measured rather than accepted.

## What changed in the code

**`year_bonus` is now on by default at 1.0**, with the numbers and the three-wave history in the
config comment.

**`prose_facts.build()` now defaults to the corpus's full yield** rather than 400 — **the cap was
silently deciding what the experiment could see.**

## What this does not do

| limitation | why |
|---|---|
| prove every density-band signal works | two signals tested, both confirmed; not a law |
| settle the ±5-point question | 1,259 items is close to 1,210; the interval is still wide |
| make the prose answers good | accuracy 0.149 — the bonus helps, the system is still weak |

## Checklist

- [x] **the set built to its full yield — 1,259 items** (tested)
- [x] **the year bonus significant: 0.110 → 0.149, b=40, c=89, p<0.0001** (tested)
- [x] **inert on documentation: b=0, c=0** — the rule confirmed in both directions (tested)
- [x] `year_bonus` **on by default**, with the three-wave history in the comment (tested)
- [x] **the build cap raised**, because the cap was deciding what the experiment could see
- [x] **wave 61's error named**: a null promoted to a refutation without a power calculation
- [x] the link to wave 52 — **the same mistake in the opposite direction**
