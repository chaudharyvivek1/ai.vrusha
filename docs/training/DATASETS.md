# The corpora — every dataset in this repository

## In the repository (committed, small, licensed MIT)

| corpus | documents | size | genre | what it tests |
|---|---|---|---|---|
| `docs/` | 30 design documents | ~200 KB | technical prose | retrieval, identifiers |
| `docs/work/` | 112 work logs | ~600 KB | technical prose | identifiers, dates |
| `docs/benchmarks/` | 58 reports | ~200 KB | tables and prose | numbers, settings |
| `examples/corpora/wiki-companies/` | **38** articles | 345 KB | encyclopedic | the graph, entities |
| `examples/corpora/arxiv-abstracts/` | **24** abstracts | 35 KB | academic | technical predicates |
| `examples/corpora/bbc-news/` | **15** articles | 54 KB | journalistic | the capitalisation limit |

**Total committed: 277 documents, ~1.4 MB.**

## Downloadable (cached at build time, not committed)

| corpus | documents | judgements | queries | what it tests |
|---|---|---|---|---|
| **scifact** (BEIR) | 5,183 | 339 | 200 | retrieval against **outside labels** |

```bash
# it is 8 MB and lives in /tmp during a build
git clone --depth 1 https://huggingface.co/datasets/mteb/scifact /tmp/scifact
```

**This is the only corpus with labels this project did not write**, and it is why the retrieval
number is believable.

## What each corpus can and cannot test

| question | the corpus that can answer it |
|---|---|
| does retrieval work on prose? | wiki-companies, bbc-news |
| does it work on **technical** prose? | docs/, docs/work/ |
| does it generalise **outside this project**? | **scifact — only this one** |
| does the graph find relations? | wiki-companies (332 edges), arxiv (8) |
| does the extractor read **lowercase** text? | bbc-news — **it does not, 0 entities** |
| does the extractor read **identifiers**? | docs/ — 45% of sentences carry one |

## The gap, stated

**Three of the six corpora are written by this project.** Every measurement on them risks
measuring the project's own vocabulary rather than the world. **`scifact` is the exception**, and
`PLAN-TEST.md` says how to add a second outside corpus.

## Licences

| corpus | licence |
|---|---|
| the project's own docs | MIT (this repository) |
| wiki-companies | Wikipedia, CC BY-SA 4.0 |
| bbc-news | BBC News dataset (`SetFit/bbc-news`), research use |
| arxiv-abstracts | arXiv, per-abstract licence |
| scifact | BEIR, CC BY-SA 4.0 |

**`vrusha ingest` requires `--licence`** and the level-1 rule refuses `unknown` rather than guessing.
