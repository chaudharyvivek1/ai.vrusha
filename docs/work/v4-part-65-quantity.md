# V4 Part 65 — a question-dependent signal: two conditions solved, one still fails

**Wave 140 · `vrusha/eval_sets/quantity.py`, `vrusha/generate/compose.py`,
`vrusha/answer.py`, `vrusha/config.py`, `tests/test_quantity_signal.py`**

## The idea the rule pointed at

Wave 63 left three conditions for a signal to rank:

1. fire on a minority of candidates
2. **be what the question asks for**
3. **not compete with a better signal**

**Conditions 2 and 3 are about the *pair* (question, signal) — so they can be engineered.**
A bonus that applies **only when the question asks for a number** satisfies both by construction:

```python
if quantity_bonus and not asks_for_quantity(question):
    quantity_bonus = 0.0        # switched off, not diluted
```

## The measurement

| quantity bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.220** | — | — | — |
| 0.5 | 0.225 | **0** | 3 | 0.25 |
| 1.0 | 0.225 | 0 | 3 | 0.25 |
| 2.0 | 0.227 | 0 | 4 | 0.13 |

**Not significant — and `b = 0` at every weight: it never made an answer worse.**

## Condition 3, verified rather than argued

On a set whose questions **do not** ask for a quantity, the bonus must change **nothing**:

```
identifier set with quantity_bonus = 1.0     b = 0    c = 0
```

**Zero discordant pairs.** Not "no significant difference" — **no difference at all**, because the
bonus is switched off before it can act. **The first time in this series that a condition was
satisfied by construction and the construction was verified.**

## Condition 1 still fails, and it is the one that matters

**How often does the signal fire?**

```
wiki sentences 2,529   with a number 1,603   (63.4%)
```

**63.4% — near the top of the 20–70% band.** Numbers are everywhere in prose about companies, so
preferring sentences with a number barely reorders anything.

**So: two of three conditions met by design, and the third fails empirically.**

## The lesson, which is the useful part

| condition | can it be engineered? |
|---|---|
| 2. be what the question asks for | **yes** — check the question before applying the bonus |
| 3. not compete with a better signal | **yes** — switch it off rather than dilute it |
| **1. fire on a minority** | **no** — it is a property of the corpus, and **it can only be measured** |

**Two of the three conditions are design problems. The third is a measurement problem, and no
amount of design solves it.** That is why wave 60's density table had to exist before this wave
could be judged.

## What this does not do

| limitation | why |
|---|---|
| prove the signal is useless | `b = 0` and `c = 3–4`; at 600 items that is not a null, it is a small trend |
| find a corpus where it would work | it needs prose where numbers are rare — **not this one** |
| move the 63% selection loss | the number has not moved since wave 50 |
| explain why numbers are so dense | Wikipedia company articles are full of dates, figures and counts |

**The third row is the honest headline.** Fifteen waves on selection, two proven bonuses, and the
0.63 loss is where wave 50 left it.

## Checklist

- [x] **a question-dependent signal implemented** — off unless the question asks (tested)
- [x] **condition 3 verified by construction: b = 0, c = 0 on non-matching questions** (tested)
- [x] every question in the set actually asks for a quantity (tested)
- [x] **0.220 → 0.225, b=0, c=3, p=0.25** — never hurts, does not help (tested)
- [x] **the density measured: 63.4%** — condition 1 fails (tested)
- [x] **the distinction recorded: 2 and 3 are design, 1 is measurement** (tested)
- [x] the bonus **off by default**, with the numbers in the config comment
- [x] **the 0.63 selection loss acknowledged as unmoved**
