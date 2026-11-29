# V4 Part 59 — the prose signal, and why a bonus that fires on everything ranks nothing

**Wave 133 · `vrusha/eval_sets/prose_facts.py`, `vrusha/generate/compose.py`,
`vrusha/config.py`, `tests/test_prose_bonus.py`**

## The hypothesis

Wave 132 measured why the identifier bonus is inert on prose: **0.1% of Wikipedia sentences
carry an identifier.** Prose names other things — companies, places, quantities — so build the
prose-shaped equivalent: a bonus for sentences containing **a number or a proper noun**.

## The set

Built the same way as the identifier set — **extracted, so every fact is present by
construction**:

```
question   what does the article say about adani enterprises?
fact       1993          (kind: number)
fact       Adani Group   (kind: proper)
```

**400 items from 38 Wikipedia articles.**

## The measurement

| prose bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.100** | — | — | — |
| 0.5 | 0.102 | 0 | 1 | **1.00** |
| 1.0 | 0.102 | 0 | 1 | **1.00** |

**No effect.** One question gained, none lost — `b = 0` again, so it does no harm, and
`p = 1.00`, so it does no good.

## The mechanism, and it is the general principle both waves share

**How often does each signal fire?**

| corpus | fact-like (this wave) | identifier (wave 130) |
|---|---|---|
| **wiki-companies** | **92.7%** | 0.1% |
| docs | 57.3% | **45.0%** |

**The prose signal fires on 92.7% of sentences.** A bonus added to almost every candidate moves
them **all** by the same amount — and a bonus that moves everything changes no ranking.

**The identifier signal fires on 45% of documentation sentences** — roughly half. It splits the
field, and **that is why it works** (p < 0.0001).

## The rule, stated once

> **A bonus helps when it fires on a minority of candidates. It does nothing when it fires on
> all of them, and it does nothing when it fires on none.**

Three measurements, one rule:

| signal | fires on | effect |
|---|---|---|
| identifier, on documentation | **45%** | **works** (p < 0.0001) |
| identifier, on Wikipedia | 0.1% | inert |
| prose facts, on Wikipedia | **92.7%** | inert |

**The middle row and the bottom row fail for opposite reasons and the same rule.** Wave 132 found
the signal too rare; this wave found it too common. **Neither can rank.**

## What this means for the next attempt

**The target is a signal that fires on roughly a third to a half of a corpus's sentences.**
Anything denser is a constant; anything rarer is a no-op.

| idea | expected density | verdict |
|---|---|---|
| a *rare* proper noun (a named entity that is not the document's subject) | unknown — **worth measuring before building** | promising |
| a date or year, when the question asks *when* | low in prose, high in news | **question-dependent, not sentence-dependent** |
| sentence position (first sentence of a chunk) | ~10% by construction | **worth measuring** |

**The first row is the honest next step, and it starts with a measurement, not a change** — which
is what the last three parts have taught.

## What this does not do

| limitation | why |
|---|---|
| make prose answers better | no signal found yet that ranks prose |
| test a question-dependent signal | this wave's bonus is sentence-level only |
| explain the 0.100 baseline | the questions are mechanically vague; a different set would answer a different question |

## Checklist

- [x] a prose fact set built from the corpus, **every fact verified by construction** (tested)
- [x] no question holds its own answer (tested)
- [x] **the bonus measured: 0.100 → 0.102, b=0, c=1, p=1.00** — no effect
- [x] **the density measured**: 92.7% on Wikipedia against 45% for the identifier signal
- [x] **the general rule stated**: a bonus helps only on a minority of candidates
- [x] the three measurements that share the rule, in one table
- [x] the next attempt specified as **a measurement first**, not a change
- [x] the bonus **off by default** (tested)
