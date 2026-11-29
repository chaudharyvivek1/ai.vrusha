# The rerankers, measured against no reranker

**Wave 153 · `vrusha/config.py`, `tests/test_rerank_measured.py`**

## The promise the config made

```python
"rerank": {
    #: `none` until a reranker has been measured against the absence of one.
    "backend": "none",
}
```

**A default held back "until measured" is a promise.** Nothing had measured it — so `none` was
holding the place on faith, which is the same thing as a preference.

**This wave measured it.**

## The measurement

| backend | recall@5 | ms per query | b | c | p |
|---|---|---|---|---|---|
| **none** | **0.700** | **11.5** | — | — | — |
| lexical | 0.725 | 24.5 | **1** | **2** | **1.00** |

**Two questions fixed, one broken, at 2.1× the latency, and p = 1.00.**

**Not significant.** Consistent with everything this programme has found at n = 40: a
one-question difference is inside the noise.

## The cross-encoder was not measured, and why

**It did not finish 40 questions inside a 290-second budget.** The first attempt timed out.

**And it has already been measured for the job next to this one:** wave 142 wired it into *answer
selection* and it scored **0.733 → 0.333, p = 0.041** — a significant regression, because
`ms-marco-MiniLM-L-6-v2` is trained on web search passages and has no signal on this corpus.

**A reranker that cannot finish inside five minutes on forty questions is not a candidate for a
default**, whatever its quality would have been.

## What this settles

**The comment is satisfied and the default stands.** `none` was right — but it was right on faith
before this wave and is right on evidence now, which is a different kind of right.

| before | after |
|---|---|
| "`none` until a reranker has been measured" | "**measured — 0.700 vs 0.725, p = 1.00, 2.1× slower**" |
| a promise | a result |

## What this does not do

| limitation | why |
|---|---|
| measure the cross-encoder at retrieval | it exceeded the time budget; wave 142 measured it for selection |
| resolve a one-question difference | n = 40 cannot; wave 53's arithmetic says 302 questions for ±10 points |
| test a different lexical weighting | alpha is 0.3; a sweep is a separate wave |
| justify a reranker on another corpus | this is 40 questions over 28 documents |

## Checklist

- [x] **`none` and `lexical` measured on the same 40 questions** (tested)
- [x] **the paired test applied**: b=1, c=2, p=1.00 — not significant (tested)
- [x] **the config comment replaced** with the numbers, so the promise is visibly kept (tested)
- [x] `none` stays the default, now on evidence rather than on faith
- [x] **the cross-encoder's absence explained**: it exceeded the time budget, and wave 142 already
      showed it losing for answer selection
