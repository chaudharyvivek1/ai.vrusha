# A predicate set for technical prose

**Wave 92 · `vrusha/store/edges.py`, `tests/test_edges.py`**

## The gap wave 91 named

The graph returned **0 edges** on 24 arXiv abstracts, because the predicate table was a
**business vocabulary** — `acquired`, `supplies`, `works_for`, `subsidiary_of`. Academic
prose states none of those.

## What was added

Eight technical predicates, in a **separate block** with a comment saying why:

| predicate | example |
|---|---|
| `proposes` | *"Schema Graph proposes Semantic Mapping"* |
| `outperforms` | *"the method outperforms the baseline"* |
| `uses` | *"Schema Graph uses Large Language Models"* |
| `extends` | *"builds on prior work"* |
| `evaluates_on` | *"evaluated on three benchmarks"* |
| `addresses` | *"addresses the chunking problem"* |
| `compared_with` | *"compared with the baseline"* |
| `derived_from` | *"derived from Schema.org"* |

Separate on purpose: a caller can tell which vocabulary produced an edge, and the
business set is untouched.

## The measurement

| corpus | before | after |
|---|---|---|
| arXiv abstracts | **0 edges** | **8 edges**, 3 predicates |
| Wikipedia companies | 307 edges | **332 edges**, 12 predicates |

```
arXiv        uses        Schema Graph -> Large Language Models
companies    acquired    Adani Defence Systems -> Alpha Design Technologies Pvt Ltd
```

**The graph now works on both genres.** The company corpus gained 25 edges because
technical predicates also fire on business prose (*"uses"*, *"compared with"*) — a
side effect worth stating rather than a hidden change.

## The extraction quality on the new edges is visibly worse

```
compared_with  While the AW M -> HAL Utility Helicopter-Marin
```

`While the AW M` is a run that began with a conjunction, and the object is truncated.
The technical predicates match looser phrases, so they expose more of `prose.py`'s
run-boundary weakness — the same class of bug wave 68 fixed for bare suffixes.

**Not fixed here**, and stated plainly: the new edges are useful for *coverage* and
noisier in *precision* than the business ones.

## Two errors, both in my own tests

**1.** `"Our method uses Large Language Models"` produced nothing — a relation needs an
entity on **both** sides, and `Our method` is not one. The test was asserting something
the extractor never claimed.

**2.** `"The tool uses Graph Database. Acme acquired Beta Systems."` produced nothing,
because `Acme` is a **one-word capital at a sentence start**, which `prose.py`
deliberately rejects. Two tests fixed by using the shapes that actually work — and both
failures are the extractor's documented rules rather than bugs.

## Checklist

- [x] technical relations are extracted (tested)
- [x] `proposes` and `uses` fire (tested)
- [x] **the business predicates still fire** (tested — no regression)
- [x] both vocabularies in one text (tested)
- [x] measured on both corpora: arXiv **0 → 8**, companies 307 → 332
- [x] the precision cost on new edges written down
- [x] two test errors recorded, both mine
