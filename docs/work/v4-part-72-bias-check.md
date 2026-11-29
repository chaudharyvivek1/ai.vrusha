# V4 Part 72 — did the new facts inflate the bonus?

**Wave 147 · `tests/test_answer_facts.py`**

## The risk wave 71 named

Eight of the sixteen new facts are **identifiers** from `ARCHITECTURE.md` — `NoRedirectHandler`,
`_check_destination`, `zlib.decompressobj`, `harvest/net.py`. **Identifiers are exactly what the
identifier bonus prefers.**

> *The set is now slightly more favourable to that bonus than it was. A later wave should check
> whether the new items changed the measured effect of the bonuses.*

**This is that check.**

## The measurement

| | items | bonus off | bonus on | b | c | p |
|---|---|---|---|---|---|---|
| **wave 130** | 15 | 0.667 | 0.733 | **0** | **1** | 1.00 |
| **wave 147** | 31 | **0.548** | **0.613** | **0** | **2** | 0.48 |

**The effect is proportionally identical: 1 in 15 (6.7%) against 2 in 31 (6.5%).**

## What that means

**The set did not inflate the bonus.** Doubling the items doubled the number of questions the bonus
fixes — **exactly as it would if the effect were a fixed proportion of the set**, which is what a
real effect looks like.

**And `b = 0` again: in thirty-one questions the identifier bonus has never made an answer worse.**

**So the conclusion from wave 130 stands, and is now better supported:** the bonus fixes about
**6.5% of questions and breaks none**. On the 400-item identifier set that same bonus was worth
**p < 0.0001** (wave 131) — because there, *every* question asked for an identifier.

## What else the numbers show

**The baseline fell from 0.667 to 0.548** — consistent with wave 71's finding that the fifteen-item
0.733 was noise-high. **The new set is harder**, not because the system got worse but because it
now includes questions the system answers less well.

## What this does not do

| limitation | why |
|---|---|
| prove the bonus's true effect | ±0.16 on 31 items; the proportion is stable, the precision is not |
| remove the bias | eight identifier facts remain, and they are legitimate questions |
| test the other bonuses on the new set | `year_bonus` and `quantity_bonus` were not re-measured here |

**The third row is a real gap.** `year_bonus` is **on by default** and was measured on the *prose*
set, not this one. **A later wave should confirm it does not hurt here** — this wave checked only
the identifier bonus.

## Checklist

- [x] **the flagged risk measured**: 1 in 15 against 2 in 31 — **the same proportion** (tested)
- [x] **`b = 0` again** — the bonus has never hurt an answer on this set (tested)
- [x] the baseline drop explained (0.667 → 0.548) as the set getting harder, not the system worse
- [x] **the remaining gap named**: `year_bonus` was not re-measured here, and it is on by default
