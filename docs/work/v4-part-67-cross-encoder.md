# V4 Part 67 — the cross-encoder, and why the proxies were better

**Wave 142 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_answer_scorer.py`**

## What seventeen waves concluded, and what happened when it was tested

Wave 66 closed with:

> *No signal available in the text identifies the sentence that answers the question. … only a
> cross-encoder, a QA training set, or an extractive QA model sees it.*

**A cross-encoder already existed in this repository** — `_OnnxScorer`, ONNX-based (no torch), 23 MB,
`ms-marco-MiniLM-L-6-v2`. **It was never wired into answer selection.** This wave wired it in and
measured it.

## The measurement

| answer scorer | accuracy | ms per answer |
|---|---|---|
| **none** (the word path + bonuses) | **0.733** | **90** |
| **cross-encoder** | **0.333** | 4,563 |

```
mcnemar: b = 6   c = 0   p = 0.041   significant
```

**Six answers broken, none fixed. A significant regression at 50× the latency.**

## Why it failed, and it is not a bug

**The model is `ms-marco-MiniLM-L-6-v2`, trained on web search passages.** On technical
documentation about *this project* it has no signal — the scores it returns are around `1e-5`, and
its ordering barely relates to which sentence answers the question.

**The identifier bonus knows something the model does not:** that a question about a setting wants
`http.rate_per_host`. **That is domain knowledge, and it is not in the model's training data.**

## The conclusion that has to be withdrawn

**Wave 66 said the bonuses were "only proxies" for the real signal.** The measurement says the
opposite:

> **The proxies were not merely proxies. They encoded domain knowledge the model does not have.**

**A cheap lexical rule that knows the vocabulary of its corpus beat a general-purpose model by
2.2× on accuracy and 50× on latency.** That is not a reason to prefer lexical rules in general — it
is a reason to **measure before replacing a working heuristic with a model**.

## What this does not do

| limitation | why |
|---|---|
| prove cross-encoders are useless | one model, one corpus, fifteen questions |
| test a domain-tuned model | none available here |
| keep the path off forever | it stays, **off by default**, because another corpus could reverse this |
| explain b=6, c=0 fully | six questions is small; the direction is what is reliable |

**The first row matters.** `b = 6, c = 0` at p = 0.041 is a significant result **on fifteen
questions** — the effect is large enough to see at that size, but the *magnitude* is not precise.

## Checklist

- [x] **the cross-encoder wired into answer selection**, not only retrieval reranking (tested)
- [x] **measured: 0.733 → 0.333, b=6, c=0, p=0.041, 90 → 4,563 ms** (tested)
- [x] **off by default**, with the numbers in the config comment (tested)
- [x] optional dependency, imported inside the branch (tested)
- [x] **wave 66's conclusion withdrawn explicitly** — the proxies encoded domain knowledge
- [x] the model named, and why it fails on this corpus
- [x] **the path kept**, because another corpus could reverse the result
