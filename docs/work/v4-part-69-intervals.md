# V4 Part 69 — no rate leaves the registry without its interval

**Wave 144 · `bench/registry.py`, `tests/test_bench_intervals.py`**

## Why

Wave 53 showed that a bare proportion is not a measurement: **0.250 on 40 questions has a 95%
interval 0.275 wide**, and waves 51 and 52 compared numbers that were inside it.

**The registry still printed every number as a point estimate.** This wave stops it.

## What it does now

```
answers        3.89  questions=40.00, accuracy=0.28 [0.16,0.43], citation_rate=0.65 [0.49,0.78]
answer_facts  11.89  questions=15.00, accuracy=0.73 [0.48,0.89]
identifier_set 9.40  questions=400.00, accuracy=0.17 [0.13,0.20]
prose_facts   22.61  questions=1259.00, accuracy=0.15 [0.13,0.17]
```

**Every rate carries a Wilson score interval, computed from the benchmark's own count.**

## What the intervals immediately revealed

| benchmark | accuracy | interval | width |
|---|---|---|---|
| **answer_facts** | **0.73** | **[0.48, 0.89]** | **0.41** |
| answers | 0.28 | [0.16, 0.43] | 0.27 |
| identifier_set | 0.17 | [0.13, 0.20] | 0.07 |
| prose_facts | 0.15 | [0.13, 0.17] | 0.04 |

**`answer_facts` reports 0.733 on fifteen questions, and its interval spans 0.41.** The number
quoted in every wave from 55 onward is **±0.2 wide**, and it was always stated as if it were
precise.

**That is the point of this wave.** The four numbers above are the same measurement style, and
**two of them are nearly meaningless as point estimates while two are tight** — and until now
nothing in the output distinguished them.

## Why Wilson rather than the normal approximation

The normal approximation returns **1.05** for a perfect score at n = 20, which is not a probability.
**Wilson is bounded at 0 and 1**, which is exactly where this project's recall scores sit:

```
wilson(20, 20) -> {low: 0.839, high: 1.0, width: 0.161}
```

**A recall of 1.00 on twenty cases is [0.84, 1.00]**, and the report now says so.

## What gets an interval, and what does not

| key | interval? | why |
|---|---|---|
| `accuracy`, `recall`, `precision`, `*_rate`, `loss`, `ceiling` | **yes** | a count divided by a count |
| `ms`, `edges`, `chars`, `questions` | **no** | not a proportion |
| **a rate with no count** | **no — and nothing is guessed** | a number whose denominator is unknown cannot be quoted with an error bar |

## What this does not do

| limitation | why |
|---|---|
| make a small sample precise | it makes the imprecision **visible**, which is the honest fix |
| bootstrap | Wilson is closed-form; the bootstrap in `evaluate.py` is for per-question data |
| cover a rate whose count key is unknown | the benchmark must report `questions`, `n`, `items`, … or get no interval |
| fix the underlying measurement | a weak check with an interval is still a weak check |

## Checklist

- [x] **every proportion gets a Wilson interval** from the benchmark's own count (tested)
- [x] **the interval shrinks with the square root of n** (tested)
- [x] **bounded at 0 and 1**, unlike the normal approximation (tested)
- [x] a latency gets **no** interval, and a rate with no count gets **none and no guess** (tested)
- [x] the registry's interval **agrees with the bootstrap** to within 0.05 (tested)
- [x] the report prints it beside the number (tested)
- [x] **the four intervals above are the finding**: two nearly meaningless, two tight
