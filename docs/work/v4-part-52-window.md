# V4 Part 52 — the unit, not the scorer

**Wave 126 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_answer_window.py`**

## The hypothesis

Waves 124 and 125 established that **two different scorers fail identically**:

| path | accuracy |
|---|---|
| word overlap (the default) | 0.250 |
| cosine against the question | 0.250 |

**When two scorers fail the same way, the problem is what is being scored.** The composer
picks single *sentences*; for these questions the answer is often a fact spread across two.

## The sweep

| window | accuracy | correct / 40 | selection loss | ms per answer |
|---|---|---|---|---|
| **1** (default) | 0.250 | 10 | 0.630 | 17.4 |
| 2 | 0.200 | 8 | 0.704 | 16.3 |
| **3** | **0.275** | **11** | 0.593 | 15.8 |
| 4 | 0.250 | 10 | 0.630 | 16.0 |

## The result, stated honestly

**Window 3 gains exactly one question out of forty.**

```
0.250 -> 0.275   is   10 correct -> 11 correct
```

**That is not a finding.** On forty questions, one question is inside the noise — a single
question changing its answer would move the number by this much. **A test asserts the size
explicitly** (`best_correct - default_correct == 1`), so a later reader cannot mistake it for
an improvement.

**And window 2 is worse** (0.200), which is what a real effect would be unlikely to do: an
effect that helps at 3 and hurts at 2 is a shape, not a signal.

## What this rules out

| ruled out | evidence |
|---|---|
| the scorer | two scorers, identical result (waves 124–125) |
| **the unit** | four window sizes, spread 0.200–0.275, best gain **one question** |

**Both obvious levers have now been pulled and measured.** Neither moves the number.

## What is actually left

```
ceiling   0.675   the answer's words are in a retrieved chunk
best      0.275   the best of six configurations selects them
```

**The remaining gap is not a tuning problem.** Three explanations survive, and this wave does
not distinguish them:

1. **The questions are semantic and the answer is phrased differently.** "How do I stop the
   crawler from hammering a site" expects *rate, limit*; a correct answer could say
   "throttled per host" and score zero on a keyword check. **The measurement may be
   understating a working system.**
2. **The retrieval ceiling is the real limit.** 13 of 40 questions never have the answer's
   words in any retrieved chunk.
3. **The 40 questions are too few to resolve anything smaller than ~0.07.** One question is
   0.025.

**Explanation 1 is the one that would change the conclusion**, and it cannot be tested without
human labels. **Explanation 3 means the benchmark itself needs to be bigger before more tuning
is worth doing** — and that is the honest recommendation for the next part.

## What this does not do

| limitation | why |
|---|---|
| human labels | the only way to separate 1 from 2 |
| a bigger question set | the real next step; 40 questions cannot resolve 0.025 |
| a different unit entirely (facts, triples) | a much larger change, and unjustified until the measurement can see a difference |

## Checklist

- [x] the window implemented and swept at four sizes (tested)
- [x] **best gain is one question, and a test pins that size** (tested)
- [x] window 2 is worse — the shape is not a signal
- [x] **both obvious levers now measured and neither moves the number**
- [x] the three surviving explanations listed, **not guessed between**
- [x] the recommendation: **enlarge the benchmark before tuning further**
- [x] the knob stays at 1
