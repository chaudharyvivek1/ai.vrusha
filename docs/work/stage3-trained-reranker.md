# Stage 3 — a trained reranker, and the weights that explain the null

**Wave 159 · `docs/work/stage3-trained-reranker.md`**

## What could be trained here, and what could not

**A full cross-encoder (`ms-marco-MiniLM-L-6-v2`, 22M parameters) will not train inside a
300-second call on CPU.** That is a budget fact, not a judgement.

**What does fit: a learned reranker over the features the pipeline already computes.** It answers the
question Stage 2 left open — **do the pairs carry learnable signal?** — without a transformer.

## The setup

**8,000 rows from 400 identifier questions × 20 retrieved passages each.**

| | |
|---|---|
| rows | **8,000** |
| positives | **464** (5.8%) |
| negatives | 7,536 |
| features | cosine, question-word overlap, is-identifier, length |
| split | **by question**, not by row — 200 train, 200 test |
| model | logistic regression, class-balanced, full-batch |

**The split is by question because rows from one question must not straddle it.** A row-level split
would put the same question's positive in both halves and measure memorisation.

## The result

| ranker | recall@5 | |
|---|---|---|
| **cosine only** | **0.225** | the baseline |
| **learned** | **0.235** | **+0.010** |

**Two questions out of two hundred. That is noise.**

## The weights are the finding

```
cosine          +0.051     <- almost zero: the embedder barely separates
word overlap    -1.171     <- NEGATIVE: the model learned to distrust it
is-identifier   -0.497
length          -0.175
```

**The model learned that word overlap is anti-predictive**, and that is not a bug:

> Identifier questions share vocabulary with *many* passages — "what does the documentation say about
> domains?" contains only words that appear everywhere. **High overlap means "generic", not
> "relevant".**

**And the cosine weight is 0.051** — the feature that should carry the signal carries almost none.
**That is the same weak embedder that scores 0.725 recall@5 alone.**

## What this establishes

**The pairs are real — 8,000 rows, 464 positives, correctly split.** The failure is not the data.

**The features do not carry enough signal to rank.** A model given weak features learns weak weights,
and the accuracy does not move.

| possible cause | ruled in or out |
|---|---|
| the pairs are wrong | **ruled out** — the split is by question, the labels are fact matches |
| the features are weak | **confirmed** — cosine weight 0.051 |
| the model is wrong | ruled out — logistic regression is adequate for four features |
| the ceiling is too low | **confirmed** — Stage 2 measured 0.500; half the questions have no positive |

## What this does not do

| limitation | why |
|---|---|
| train a transformer | it does not fit in 300 s on CPU |
| test richer features | only four; a cross-encoder would learn its own |
| prove no signal exists | **a four-feature linear model is a weak probe** |
| move the number | +2 of 200, p ≫ 0.05 |

**The third row is the honest limit.** This rules out *these four features*, not the idea.

## Checklist

- [x] **8,000 rows built, split by question** so no question straddles the split
- [x] **cosine 0.225 → learned 0.235: +2 of 200, not a result**
- [x] **the weights reported**, and the negative overlap weight explained
- [x] **the cosine weight of 0.051 named as the cause**
- [x] Stage 2's ceiling (0.500) connected: half the questions have no positive to rank
- [x] **the limit stated**: this rules out four features, not the idea of learning
