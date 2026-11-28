# A multi-step goal

**Benchmark:** `multistep` · **measures:** research three companies, then compare · **run:** 2026-11-28

## The numbers

| | single agent | orchestrated |
|---|---|---|
| facts found | 2 of 3 | **3 of 3** |
| context for the compare step | 22,970 chars | **921 chars** |
| seconds | 0.03–0.04 | 0.24–0.36 |
| board entries | — | 6 |

## What each number is

- **facts**: how many of the three companies appear in what the final step could see
- **context**: the characters the compare step was given — raw text for one agent,
  distilled findings for the hierarchy (**25× smaller**)
- **seconds**: the hierarchy is **~8× slower**, and both numbers are the finding

## Why this is the first win

Part 35 measured the hierarchy as identical quality with 42 board entries — **and its
workers were all failing silently** on a thread-bound SQLite connection. With that
fixed, the hierarchy does what it is for: step 2 receives *evidence* rather than raw
text, and covers every company instead of two.

## Method

38 company articles, three research tasks and one compare task in two stages.
Reproduced twice with identical results.


## Wave 88: five sectors, not one

| set | single agent | orchestrated | context: single | context: orch |
|---|---|---|---|---|
| IT | **2/3** | **3/3** | 28,268 | **632** |
| banks/insurance | 3/3 | 3/3 | 28,547 | **632** |
| pharma | 3/3 | 3/3 | 27,972 | **632** |
| cement/steel | 3/3 | 3/3 | 28,890 | **632** |
| energy | 3/3 | 3/3 | 26,731 | **632** |

**The context win is universal: ~28,000 characters become a 632-character brief, a 45x
reduction in every set.** The **fact-coverage** win is conditional: orchestration never
loses (3/3 in all five), and the single agent lost a company **once in five**.

So the honest claim is: *orchestration guarantees the compare step sees every company at
1/45th of the context; the single agent usually matches it on facts and always costs 45x
more context.*
