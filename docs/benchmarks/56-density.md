# Signal density, measured before building

**Benchmark:** `density` · **measures:** how often a candidate signal fires · **run:** 2026-11-29

## Why

Wave 59's rule: **a bonus helps when it fires on a minority of candidates, does nothing when it
fires on all of them, and nothing when it fires on none.** So the next signal is chosen by
density -- and density costs one pass over the corpus.

## The table

| signal | wiki-companies | bbc-news | docs |
|---|---|---|---|
| first_sentence | 1.5% | 0.4% | 2.4% |
| **has_year** | **49.9%** USABLE | 3.2% | 1.1% |
| has_percentage | 0.8% | 0.0% | 0.0% |
| has_superlative | 10.8% | 8.1% | 7.3% |
| has_quote | 2.8% | 0.0% | 8.9% |
| **has_rare_proper_noun** | 74.5% | 0.0% | **34.5%** USABLE |
| has_number_and_unit | 12.7% | 0.7% | 0.3% |

Band: 20% - 70%. **Two candidates land in it.**

## The falsifiable prediction

**`has_year` fires on 49.9% of Wikipedia sentences -- almost exactly the identifier signal's 45%
on documentation, which worked.**

**So the rule predicts: a year bonus should produce a significant effect on the Wikipedia corpus.**

**That prediction is written down before the test.** If the year bonus does *not* work at 49.9%,
**the rule is wrong** and density is not what makes a signal rank. **Either outcome is a result.**

## The bug this found

**`first_sentence` read 0.0% on every corpus** -- the index counted across the whole flattened
sentence list, so only the first sentence of the first document scored.

**A density of zero is exactly what the rule predicts for a dead signal** -- so the number looked
like a *finding* when it was a **bug**. **A prediction that explains a zero is dangerous**, because
it makes the bug look like confirmation. Third time in this programme a measurement broke at its
first element (waves 106, 107, 109).
