# V4 Part 54 — the paired test, and what it settles

**Wave 128 · `vrusha/evaluate.py`, `tests/test_paired.py`**

## Why a paired test

Wave 127 measured the noise floor: **two independent intervals on 40 questions are 0.275
wide**, so 0.250 against 0.275 is unreadable.

**But waves 51 and 52 measured both configurations on the *same* 40 questions.** That is
**paired data**, and the pairing is the whole difference. Only the **discordant** pairs
matter:

```
b = baseline right, candidate wrong
c = baseline wrong, candidate right
```

Questions both get right — or both get wrong — say nothing about which is better. Under the
null the two are equally likely, so `b` is binomial with `p = 0.5` over `b + c` trials.

## What it settles

### The semantic path (wave 51)

```
b = 4    c = 4    discordant = 8    statistic 0.125    p = 0.72
```

**Not significant — and this refines wave 51 rather than repeating it.**

Wave 51 said *"identical accuracy, so the semantic path does not help"*. **That was read as
"the path is inert". It is not.** It **changes 8 of the 40 answers** — four fixed, four broken.
**The change is real; the signal is not.**

**That is a different finding, and a more useful one:** the embedder is doing something to the
ranking, and what it does is **as likely to be wrong as right**. It is not a null operation —
it is an uninformative one.

### The sentence window (wave 52)

```
b = 3    c = 4    discordant = 7    statistic 0.000    p = 1.00
```

**Not significant.** Window 3 fixes four and breaks three — the same coin.

**Wave 52 called its gain "one question, which is not a finding". The paired test says the same
thing more precisely: the net gain is one, and the churn underneath it is seven.**

## What this means for every earlier comparison

| wave | claim | paired verdict |
|---|---|---|
| 51 | "semantic selection does not help" | **correct, and now precise**: 8 answers change, net zero, p = 0.72 |
| 52 | "window 3 gains one question" | **correct**: 7 answers change, net one, p = 1.00 |

**Neither claim changes. Both become checkable** — and a future change now has an instrument
that can see a real effect at n = 40 if it is big enough.

**How big is big enough?** With 40 questions, a candidate must win about **8 discordant
questions against 1 or 2** to reach p < 0.05. That is the effect size this set can detect, and
it is worth knowing before spending another wave on a subtle change.

## What this does not do

| limitation | why |
|---|---|
| make a small effect visible | 40 questions still cannot see one; the pairing makes a *large* effect visible, not a small one |
| replace the larger set | 302 questions remain the answer for ±10 points |
| judge answer *quality* | still a keyword check; a paired test on a weak measure is still a weak measure |

**The last row matters.** A paired test raises the **power** of a weak measure; it does not
improve the measure. **A significant result on a keyword check is still a result about
keywords.**

## Checklist

- [x] McNemar implemented with the continuity correction (tested)
- [x] a clear winner is significant (tested); a coin flip is not (tested)
- [x] only discordant pairs counted (tested); mismatched lengths raise (tested)
- [x] **applied to the real comparisons**: semantic p = 0.72, window p = 1.00, neither
      significant
- [x] **wave 51's conclusion refined**: the semantic path changes 8 answers and nets zero —
      uninformative, not inert
- [x] the **detectable effect size** stated: about 8 discordant wins against 1–2 losses
- [x] the outcomes kept in the report so any two runs can be compared (tested)
- [x] **the limit named**: a paired test raises power, not the quality of the measure
