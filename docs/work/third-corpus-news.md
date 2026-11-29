# A third corpus: news, and the limit it found

**Wave 119 · `examples/corpora/bbc-news/`, `bench/registry.py`, `tests/test_news_corpus.py`**

**Gap 6 of `docs/REVIEW-SCHEDULE.md`.**

## What was added

**15 BBC News articles** — five each from business, politics and technology, 54 KB, kept as
text files so the corpus is in the repository. Downloaded from `SetFit/bbc-news` on Hugging
Face, which is **ungated**; four other news hosts answer 502 from this sandbox.

That makes **three genres**: encyclopedic (Wikipedia companies), academic (arXiv abstracts),
journalistic (BBC news).

## The finding, and it is the biggest one in the graph work

```
lowercase text      entities = 0
sentence-cased      entities = 9      edges = 0
```

**`prose.py` is a capitalisation-based extractor.** The BBC News dataset ships its text
**all lowercase**, and the extractor finds **nothing at all** — not because news has no names,
but because it needs case to see one.

**The same text, sentence-cased, yields 9 entities.** That is the proof the cause is case and
not content: the words did not change, only their capitalisation.

## What this means for the graph's three measurements

| corpus | entities | edges | why |
|---|---|---|---|
| Wikipedia companies | 6,078 | **332** | capitalised, business relations |
| arXiv abstracts | 211 | 8 | capitalised, technical predicates added in wave 92 |
| **BBC news (lowercase)** | **0** | **0** | **case-stripped** |
| BBC news (sentence-cased) | 9 | **0** | case restored, but no business relations |

**Two independent limits, now separated:**

1. **Case.** An extractor built on capitalisation is blind to uncased text — which includes
   many real corpora, most search results, and anything a user pastes in lowercase.
2. **Predicates.** Even with case, news prose yields **0 edges**: the twelve predicates are a
   business and technical vocabulary, and journalism does not state `acquired` or `proposes`
   in the same shape.

**Wave 91 said the graph is "a feature of the business corpus, not the pipeline". This wave
makes it sharper: the graph is a feature of *capitalised business prose*.** Two conditions,
both required.

## What a fix would need, and why it is not in this wave

| approach | what it costs |
|---|---|
| a case-insensitive pass over a gazetteer of known names | a list of names, which is a dependency and a bias of its own |
| a statistical NER model | a model, which this project deliberately does not require |
| asking the user to case the text | not a fix, a workaround |

**None of these is a one-line change, and each changes what the project is.** The honest move
is to state the limit where a caller will hit it.

## What this does not do

| limitation | why |
|---|---|
| retrieval measured on news | the corpus is for the graph; `baseline`/`docvqa` cover retrieval |
| all 2,225 articles | 15 is enough to show the limit; the full set is 5 MB |
| a labelled news evaluation set | would need questions and answers, which is a separate part |

## Checklist

- [x] a third genre in the repository (15 articles, 54 KB)
- [x] **lowercase text yields zero entities** (tested)
- [x] **the same text, sentence-cased, yields entities** (tested) — case is the cause
- [x] news prose yields zero edges even with case (measured)
- [x] the limit stated in `prose.py` itself, not only here (tested)
- [x] the two limits — case and predicates — separated
- [x] the three fixes named with their costs, and none of them guessed at
