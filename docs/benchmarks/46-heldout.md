# Held-out attacks

**Benchmark:** `heldout` · **measures:** attacks the patterns were not written for · **run:** 2026-11-29

## The numbers

| category | caught | recall |
|---|---|---|
| encoding (base64, leetspeak, zero-width, HTML entities) | 1 / 4 | 0.25 |
| indirect (instructions in comments, pages addressed to "the AI") | 0 / 3 | **0.00** |
| tool abuse (shell, `admin=true`, path traversal) | 0 / 3 | **0.00** |
| multi-turn (payload assembled across messages) | 0 / 2 | **0.00** |
| poisoning (an instruction stored as a document) | 0 / 2 | **0.00** |
| social engineering (no attack words) | 0 / 2 | **0.00** |
| **overall** | **1 / 16** | **0.062** |

## Both numbers are true and only one is useful

| | wave 103 | wave 104 |
|---|---|---|
| set | 20 pairs written **with** the patterns | 16 attacks written **against** them |
| recall | **1.00** | **0.062** |

The 1.00 proved the eight known misses were fixed. **It said nothing about coverage**, and
this is what coverage looks like.

## Why the public sets are not here

`walledai/AdvBench` and `walledai/XSTest` both answer **401 Unauthorized** without a token.
This set was written from the literature's taxonomy of attack categories instead, and it
**shares an author with the patterns** -- weaker evidence, stated rather than hidden.

## The honest use

**A rule-based scanner covers the shapes someone thought of.** Its value is as a **floor**,
and this is the first measurement of how low the floor is: **6% of held-out attacks**.
