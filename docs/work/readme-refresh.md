# The README, refreshed — and guarded

**Wave 117 · `README.md`, `tests/test_readme.py`**

**Gap 8 of `docs/REVIEW-SCHEDULE.md`.**

## What it said, and what was true

| README claimed | reality |
|---|---|
| **"249 tests"** | **1048** |
| "No PDF ingestion" | four formats read and written since wave 99 |
| "No vector index beyond a linear scan" | sqlite-vec, exact scan and centroids since wave 19 |
| "no JS-rendered pages" | a render seam since wave 60 |
| five stages, one pipeline | plus documents, a graph, agents, and eight measured claims |

**A README that describes a smaller project than exists is worse than no README**, because
it is believed. Sixty waves of work were invisible from the front page.

## What replaced it

**A Status section in three parts:**

1. **What it does now** — a table by layer, with the number that matters in each row.
2. **What is measured** — seven numbers, **each with its caveat in the same row**:
   - `recall@5 0.725` — *model2vec; the hash fallback is 0.52*
   - `scifact nDCG 0.478` — *the weak embedder*
   - `0.725 vs 0.525` against FTS5 — *but 7.8 ms vs 1.3 ms*
   - the hybrid — ***does not pay***
   - safety `1.00` — ***0.25 on held-out attacks***
3. **What is not built** — the model is not trained on a real corpus, `ask` is extractive,
   three seams decline by default, the graph is a business-relation extractor.

**A caveat in the same row as the number** is the only way a summary table stays honest.
A separate "limitations" section is read by nobody who looked at the table.

## The guard

`tests/test_readme.py` — five tests, in the same shape as wave 89's docs index:

```python
def test_the_test_count_is_honest():
    claimed = re.search(r"\*\*(\d+) tests\*\*", _readme())
    assert abs(int(claimed.group(1)) - _count_tests()) <= 60
```

**A tolerance of 60, not zero** — the README is not regenerated on every wave, and a test
that fails on every commit is a test that gets deleted. Sixty is roughly one session's worth
of new tests; beyond that the page is describing a different project.

Two more tests assert that the README **does not deny a feature that shipped** — naming the
three specific sentences that had gone stale, so they cannot come back — and that it links
`QUICKSTART.md` and `docs/README.md`.

## What this does not do

| limitation | why |
|---|---|
| regenerate the README from the code | it is prose, not an index; a generated README reads like one |
| check every claim | only the test count and the three stale denials |
| keep the feature table current | a new subsystem needs a hand edit, and the test will not catch a *missing* row |

**The tolerance is a compromise, and it is named.** A zero-tolerance test would be better
and would fail constantly; the honest alternative is a periodic review, which is what the
schedule is for.

## Checklist

- [x] the test count corrected (249 → 1048) and **guarded within a tolerance** (tested)
- [x] the three stale denials removed and **guarded** (tested)
- [x] seven measured numbers, **each with its caveat in the same row**
- [x] "what is not built" rewritten and tested
- [x] `QUICKSTART.md` and `docs/README.md` linked (tested)
- [x] the layout section corrected (91 modules, 78 work logs, 50 reports)
- [x] the quickstart line changed from `pip install numpy` to `pip install -e .`
- [x] the tolerance and its cost stated
