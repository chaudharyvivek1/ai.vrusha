# V4 Part 66 — two structural hypotheses, both wrong

**Wave 141 · `vrusha/eval_sets/shape.py`, `tests/test_answer_shape.py`**

## What this wave asked

Waves 49–65 tried **six signals** and moved the selection loss not at all. Before a seventh,
this wave asked a different question:

> **Is there a *shape* difference between a right answer and a wrong one?**

Two cheap hypotheses:

1. **Single-chunk assembly** — the answer only uses one retrieved chunk, so a fact split across two
   chunks can never be assembled.
2. **Dilution** — the answer quotes too many sentences, so the right one is buried.

## Hypothesis 1: wrong

**Answers already cite 3–6 chunks.**

```
citations per answer: {3: 13, 4: 14, 5: 11, 6: 2}
```

`compose_answer` iterates every hit and can take sentences from all of them. **A fact split across
two retrieved chunks can be assembled — and usually is.** The single-chunk theory is dead.

## Hypothesis 2: wrong

| | n | mean answer length |
|---|---|---|
| **correct** answers | 10 | **982 chars** |
| wrong answers | 30 | 1024 chars |

**A 4% difference — the same length.** The answer is not diluted relative to a right one, because
**both are the same size.** Truncating would not help.

## What the two eliminations leave

**Six signals tried, two structural hypotheses eliminated, and the loss is still 0.63.**

**The remaining explanation is narrow, and it is not a shape problem:**

> **No signal available in the text identifies the sentence that answers the question.**

Every bonus this series tried — identifier, year, quantity, proper noun — is a **proxy** for
"this sentence is the kind a reader wants". None of them is "this sentence contains the answer",
because **that property is not visible in the words of a single sentence.** It is a relation
between the question and the sentence, and the only things that see it are:

| mechanism | what it costs |
|---|---|
| a cross-encoder reranker | a model, ~100 MB, and latency per candidate |
| a question–answer training set | labels this project does not have |
| an extractive QA model | a dependency the project deliberately avoids |

**This is why the answer layer has not moved.** Not because the signals were badly chosen, but
because **the right signal is not lexical, and every cheap signal is.**

## What this does not do

| limitation | why |
|---|---|
| prove no lexical signal exists | two shape hypotheses and six bonuses tested; not exhaustive |
| test a cross-encoder | not installed here |
| explain the 10 correct answers | why *those* work is a separate question |
| move the number | it did not move, and that is the result |

## Checklist

- [x] **hypothesis 1 tested and wrong** — answers cite 3–6 chunks (tested)
- [x] **hypothesis 2 tested and wrong** — 982 against 1024 chars, a 4% difference (tested)
- [x] the shape comparison reported for right and wrong answers separately (tested)
- [x] **both eliminations recorded in the module**, not only in a work log (tested)
- [x] the narrowed conclusion: **no signal visible in a single sentence identifies the answer**
- [x] the three mechanisms that would see it, with their costs
- [x] **the number did not move, and that is stated as the result**
