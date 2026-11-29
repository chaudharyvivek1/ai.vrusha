# A third genre: news

**Benchmark:** `news_corpus` · **measures:** what the graph finds in news · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| articles | 15 |
| **entities, lowercase text** | **0** |
| **entities, sentence-cased** | **9** |
| edges | **0** |

## The finding

**`prose.py` is a capitalisation-based extractor.** The BBC News dataset ships lowercased
text, and the extractor finds **nothing at all** -- not because news has no names, but because
it needs case to see one. **The same text, sentence-cased, yields 9 entities**: the words did
not change, only their capitalisation.

## The graph across three genres

| corpus | entities | edges | why |
|---|---|---|---|
| Wikipedia companies | 6,078 | **332** | capitalised, business relations |
| arXiv abstracts | 211 | 8 | capitalised, technical predicates |
| **BBC news (lowercase)** | **0** | **0** | **case-stripped** |
| BBC news (sentence-cased) | 9 | **0** | case restored, no business relations |

**Two independent limits:** an extractor built on capitalisation is blind to uncased text;
and even with case, news prose yields no edges, because the twelve predicates are a business
and technical vocabulary.

**The graph is a feature of *capitalised business prose*.** Two conditions, both required.

## What this does not measure

Retrieval on news (this corpus is for the graph) - all 2,225 articles (15 shows the limit) - a
labelled news evaluation set.
