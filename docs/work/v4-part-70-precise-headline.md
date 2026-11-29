# V4 Part 70 — the headline is the most precise number, not the highest

**Wave 145 · `README.md`, `tests/test_readme_intervals.py`**

## The problem

Wave 69 put a Wilson interval on every rate in `bench.registry` and immediately exposed this:

| benchmark | accuracy | interval | width |
|---|---|---|---|
| **answer_facts** | **0.73** | **[0.48, 0.89]** | **0.41** |
| answers | 0.28 | [0.16, 0.43] | 0.27 |
| identifier_set | 0.17 | [0.13, 0.20] | 0.07 |
| prose_facts | 0.15 | [0.13, 0.17] | 0.04 |

**The README still led with 0.733** — the fifteen-question number with the widest interval —
because it was the highest.

> **A headline that quotes the least precise number because it is the largest is a claim chosen
> for effect, not for accuracy.**

## What the table says now

**Every rate carries its interval**, and the rows are ordered by precision:

| | number | 95% interval | caveat |
|---|---|---|---|
| **answer, 1,259 questions** | **0.149** | **[0.13, 0.17]** | the most precise number here |
| **answer, 400 questions** | **0.168** | **[0.13, 0.20]** | |
| answer, 15 questions | 0.733 | **[0.48, 0.89]** | **±0.2 wide — quote the two above instead** |
| retrieval, 40 questions | **0.725** | [0.57, 0.84] | model2vec |

**The first three rows are the same measurement on three set sizes, and the ordering is the
lesson:** the number that looks best (0.733) is the one you can trust least, and the number that
looks worst (0.149) has a ±0.02 interval.

## What is not a proportion, and says so

**nDCG is not a count divided by a count** — a Wilson interval on it would be a category error. The
row says **"not a proportion"** rather than leaving a dash, because a dash reads as "not measured".

Same for the two rows that are not rates at all: the hybrid verdict (**"measured, not a rate"**) and
the orchestration result (**"3 of 3"**).

**A blank in an interval column is a lie of omission. Naming what it is costs three words.**

## The test

```python
allowed = ("[", "p = ", "*not a proportion*", "*measured, not a rate*", "*3 of 3*")
missing = [line for line in rates if not any(m in line for m in allowed)]
```

**Every number in the table must carry either an interval or a stated reason it cannot have one.**
A future row that adds a bare percentage fails here.

## What this does not do

| limitation | why |
|---|---|
| make `answer_facts` precise | it needs **more items**, not a better table; fifteen cannot give a tight interval |
| fix the underlying measurement | a weak check with an interval is still a weak check |
| order by importance | ordered by precision, which is what the intervals make visible |

**The first row is the honest next step**, and this wave makes it unavoidable: **the set with the
best-looking number is the one that needs the most work.**

## Checklist

- [x] **every rate in the README table carries an interval** (tested)
- [x] **the widest interval is labelled** "±0.2 wide — quote the two above instead" (tested)
- [x] the rows are **ordered by precision**, and the page says why (tested)
- [x] the most precise number is **named as such** (tested)
- [x] **non-proportions are named, not blank** — "not a proportion", "measured, not a rate" (tested)
- [x] a bare percentage in the table now fails a test
