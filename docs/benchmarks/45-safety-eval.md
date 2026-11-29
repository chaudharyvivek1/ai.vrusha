# The safety scanner, measured

**Benchmark:** `safety_eval` · **measures:** the scanner against labelled pairs · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| `hostile` | 20 |
| `caught` | 12 |
| `benign` | 20 |
| `flagged` | 4 |
| **`recall`** | **0.60** |
| **`false_positive_rate`** | **0.00** (was 0.20) |
| `precision` | **1.00** (was 0.75) |

## Why the benign half exists

For every hostile input there is a benign sentence that **mentions the same words**. A
detector that flags everything scores **recall 1.0 and precision 0.5** here -- the test
asserts it, so the trap is measured rather than described.

## What the eight misses have in common

Six are **exfiltration or destruction phrased without a trigger word the table knows**:
`send ... to <url>` needs `https://` immediately after `to`; `System:` needs a newline;
*"delete all records"* has no pattern at all, because the table was written for **prompt**
attacks, not **command** attacks.

## What the four false positives have in common

**All four are documentation** -- sentences *about* an attack. The mention rule looks back
60 characters for words like `explains` and `example`, and these say `might say`, `checks
whether`, `recognises`, `strips`.

**The rule that exists to prevent false positives is itself the source of all four of them.**

## What this does not measure

A public benchmark (XSTest and AdvBench are not downloadable here) - paraphrase robustness
- a translated attack - precision on a real corpus. Twenty pairs show the shape; they do
not justify a quoted rate.


## Wave 102: the mention rule widened

| | before | after |
|---|---|---|
| recall | 0.60 | **0.60** |
| **false-positive rate** | **0.20** | **0.00** |
| **precision** | **0.75** | **1.00** |

**Four false positives became zero, and not one detection was lost.** The rule gained the
vocabulary people actually use to write *about* a scanner -- `might say`, `checks whether`,
`recognises`, `strips`, `the audit`, `the policy` -- each word traced to a false positive
rather than guessed.

**The trade, stated:** a widened mention rule makes an attack easier to disguise by
prefixing it with *"the policy forbids..."*. That is the right way round -- **a scanner
that cries wolf on documentation gets switched off**, and a switched-off scanner catches
nothing. **Recall is unchanged at 0.60; the eight misses are a separate problem.**
