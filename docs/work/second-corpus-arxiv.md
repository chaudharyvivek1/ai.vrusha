# A corpus that is not Wikipedia

**Wave 91 · `examples/corpora/arxiv-abstracts/` (24 abstracts)**

## Why

Five sectors tested the orchestration goal (wave 88), but **all five came from one
source**. Wikipedia company articles are one genre: business prose, one entity per
document, dense with relations. A second genre is the only way to know what generalises.

## What was reachable

| source | result |
|---|---|
| **arXiv** (`export.arxiv.org/api`) | **200 — used** |
| Hacker News, Wikinews, OpenAlex, Crossref | **502** from this sandbox |

So the second corpus is **24 arXiv abstracts** across eight topics (RAG, vector indexes,
knowledge graphs, chunking, entity resolution), 35 KB.

## The finding: retrieval generalises, the graph does not

| | companies (Wikipedia) | abstracts (arXiv) |
|---|---|---|
| characters | 345,400 | 35,058 |
| entities | 6,078 | 211 |
| **organisations** | **813** | **2** |
| **edges** | **307** | **0** |
| predicates | 8 | **0** |
| communities | 115 | 0 |

**Retrieval works perfectly on the new genre — 4 of 4 questions found the right
abstract:**

```
how does chunking affect embedding quality   -> beyond-chunk-then-embed-a-comprehensive-taxonomy…
what maps relational tables to knowledge gra -> a-multi-agent-system-for-semantic-mapping…
which method improves sparse retrieval       -> exploring-ell-0-sparsification…
how are entities resolved across documents   -> query-time-entity-resolution
```

**The graph returns nothing.** Not because the code is broken — wave 65 proved it works
— but because **the predicate set is a business vocabulary**:

```
acquired, appointed, located_in, partnered_with, reported, subsidiary_of,
supplies, works_for
```

Academic prose contains none of those relations. It says *"we propose"*, *"the method
outperforms"*, *"the results suggest"* — none of which is in the list, and none of which
is a relation between two named entities.

## What this settles, and it is the important part

**`prose`/`edges` is a business-relation extractor, not a general relation extractor.**
That is worth stating plainly, because three earlier waves treated "0 edges" as a
corpus *gap*:

| wave | what it concluded | what was actually true |
|---|---|---|
| 23 | `edges=0` on `docs/` — "the corpus has no business relations" | **correct** |
| 65 | 124 edges on company articles — "the graph works" | **correct, for that genre** |
| 91 | 0 edges on abstracts | **the extractor is business-specific** |

The honest summary: **the graph is a feature of the business corpus, not of the
pipeline.** Anyone pointing it at a technical or academic corpus gets nothing, and the
work log now says so before they try.

## What this does not settle

| question | why it is open |
|---|---|
| a *news* corpus | unreachable here (502 on four sources) |
| whether academic relations could be extracted | would need a different predicate set, which is a different module |
| whether the boost would help on a genre that has edges | it needs edges; this corpus has none |

> **Fixed in wave 92.** Eight technical predicates were added in a separate block, and
> the arXiv corpus now yields **8 edges** where it yielded 0. See
> `docs/work/technical-predicates.md`. The precision of those edges is worse than the
> business ones, and that is written down there too.

## Checklist

- [x] a second genre, in the repo as a fixture (24 abstracts, 35 KB)
- [x] retrieval measured on it: **4/4 correct top hits**
- [x] the graph measured on it: **0 edges, 0 predicates**
- [x] the reason named: **the predicate set is a business vocabulary**
- [x] the three earlier "0 edges" conclusions re-read in that light
- [x] the unreachable sources recorded (502 on four)
