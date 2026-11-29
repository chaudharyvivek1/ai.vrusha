# V4 Part 73 — every default, verified on the fact set

**Wave 148 · `tests/test_answer_facts.py`**

## The last unchecked default

Wave 72 closed with a gap it named itself:

> *`year_bonus` is **on by default** and was measured on the **prose** set, not this one. A later
> wave should confirm it does not hurt here.*

**This is that check — and the last default on this corpus.**

## The measurement

| | items | `year_bonus` off | on | b | c | p |
|---|---|---|---|---|---|---|
| **answer_facts** | 31 | **0.613** | **0.613** | **0** | **0** | 1.00 |

**Zero discordant pairs. The bonus changes nothing at all.**

## Why inert is the right answer here

**Wave 62 measured the density:** years are on **1.1% of documentation sentences** and **49.9% of
Wikipedia sentences.** On documentation the bonus fires on almost nothing — so it cannot reorder
anything, in either direction.

**That is exactly what the density rule predicts**, and this is the fourth confirmation of it:

| corpus | density | effect |
|---|---|---|
| docs | 1.1% | **b=0, c=0 — inert** |
| wiki | 49.9% | p < 0.0001 — works |
| docs (identifier) | 45% | p < 0.0001 — works |
| wiki (prose facts) | 92.7% | p = 1.00 — inert |

## Every default, now verified on this corpus

| default | value | effect on `answer_facts` | breaks anything? |
|---|---|---|---|
| `identifier_bonus` | **0.5** | **+2 of 31** (6.5%) | **no — b = 0** |
| `year_bonus` | **1.0** | **nothing** (b=0, c=0) | no |
| `semantic_selection` | `False` | — | rejected: strictly dominated |
| `answer_window` | `1` | — | rejected: one question in forty |
| `prose_bonus` | `0.0` | — | rejected: fires on 92.7% |
| `proper_bonus` | `0.0` | — | rejected: **significant regression** |
| `answer_scorer` | `none` | — | rejected: **significant regression** |

**Both defaults that are on have `b = 0` on this set — neither has ever made an answer worse.**

## What this does not do

| limitation | why |
|---|---|
| show `year_bonus` helps anywhere but prose | it helps there (p < 0.0001) and is inert here — a corpus-dependent default |
| test the fact set at ±0.05 | 31 items gives ±0.16 |
| check `identifier_bonus` on the prose set | measured on the identifier set (p<0.0001) and here (6.5%, b=0) |

**The first row is the interesting one: `year_bonus` is on by default and does nothing on
documentation.** It is on because prose is the case where it pays, and it costs nothing where it
does not — **which is the only justification a default needs.**

## Checklist

- [x] **`year_bonus` measured on the fact set: b=0, c=0, accuracy identical** (tested)
- [x] the result explained by wave 62's density measurement — **1.1%**
- [x] **the fourth confirmation of the density rule**, in one table
- [x] **every default, with its evidence, on one page** — including the four rejected
- [x] the justification for a default that does nothing: **it costs nothing where it does not pay**
