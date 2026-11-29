# The answer, against a fact it must contain

**Benchmark:** `answer_facts` · **measures:** the answer against a named fact · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| questions | 15 |
| answered | **15** |
| **correct** | **7** |
| `accuracy` | **0.667** |

## Why this set exists

Waves 124-128 measured **0.250** with a *keyword* check and closed with the honest limit: *a
paired test raises the power of a measure; it does not improve the measure.* This set replaces
keywords with **facts** -- a string a correct answer must contain, and why.

| | keyword set | **fact set** |
|---|---|---|
| example | `rate`, `limit` | `http.rate_per_host` |
| why required | not stated | **stated per item** |
| accuracy | 0.250 | **0.667** |

**The keyword check was understating the system by nearly half.**

## The 9 items that were wrong

**The first version had 9 of 15 facts that were not in the document at all** -- written from
memory of what the documents say. `rate limit` is the right *idea*; the document says
`http.rate_per_host`.

**An item whose target does not exist measures nothing**, and its score is worse than no score
because it looks like a measurement. A test now asserts every fact is present in its own
document -- **it would have caught all nine on the first run.**

## What the corrected set shows

**The misses are all named settings and flags:**

```
how do I stop the crawler from hammering    missing 'http.rate_per_host'
how are redirects limited                   missing 'http.max_redirects'
what must a script have before it will run  missing 'allow-scripts'
```

**The system finds the passage that explains the concept and does not surface the identifier a
reader would need.** A sharper diagnosis than "the answers are wrong".

## Wave 130: preferring the identifier

Every miss was an identifier (`http.rate_per_host`, `http.max_redirects`, `allow-scripts`), so a
bonus was added for sentences that name one:

| bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** (default) | **0.667** | -- | -- | -- |
| 0.5 - 2.0 | **0.733** | 0 | 1 | 1.00 |

**One question gained, none lost** -- `b = 0` means the bonus **never made an answer worse on
this set**. That is the first change in seven parts that is not a trade.

**And it is still not significant**: one discordant pair gives p = 1.00. **A change that never
hurts and once helps is a good candidate, not a proven improvement**, and the knob stays off.

**The set is biased toward the fix** -- all 15 items are about settings and flags, which is
exactly what the bonus targets. **This set cannot say whether the bonus helps in general.**

## What this does not measure

A paraphrase ("per-host throttling" still fails) - the whole system (15 items, all about the
harvest and address layers) - human judgement (still automatic).

**The set's own bias, stated:** every fact is a *name* or a *number* -- easy to check and easy to
miss. **300 such items would be a fair benchmark; 15 demonstrates the method.**
