# The prose signal, and why it cannot rank

**Benchmark:** `prose_facts` · **measures:** a bonus for quantities and proper nouns on
Wikipedia · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| questions | 400 |
| correct | 40 |
| `accuracy` | **0.100** |
| **`signal_fires`** | **0.927** |

| prose bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.100** | -- | -- | -- |
| 0.5 | 0.102 | 0 | 1 | **1.00** |
| 1.0 | 0.102 | 0 | 1 | **1.00** |

**No effect.**

## The mechanism

| corpus | fact-like (this benchmark) | identifier (wave 130) |
|---|---|---|
| **wiki-companies** | **92.7%** | 0.1% |
| docs | 57.3% | **45.0%** |

**The prose signal fires on 92.7% of sentences.** A bonus added to almost every candidate moves
them **all** by the same amount -- and a bonus that moves everything changes no ranking.

**The identifier signal fires on 45% of documentation sentences** -- roughly half. It splits the
field, and that is why it works (p < 0.0001).

## The rule

> **A bonus helps when it fires on a minority of candidates. It does nothing when it fires on all
> of them, and it does nothing when it fires on none.**

| signal | fires on | effect |
|---|---|---|
| identifier, on documentation | **45%** | **works** (p < 0.0001) |
| identifier, on Wikipedia | 0.1% | inert |
| prose facts, on Wikipedia | **92.7%** | inert |

**The last two fail for opposite reasons and the same rule.** Wave 132 found the signal too rare;
this wave found it too common.

## What this does not measure

A question-dependent signal (this one is sentence-level only) - why the baseline is 0.100 (the
questions are mechanically vague) - whether a *rare* proper noun would fire at the right density.
