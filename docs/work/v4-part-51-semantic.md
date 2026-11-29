# V4 Part 51 — semantic selection, measured, and it does not help

**Wave 125 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_semantic_selection.py`**

## The hypothesis

Wave 124 named the mechanism exactly:

> *`compose_answer` scores sentences by **term overlap with the question**, and the question
> and the answer rarely share terms. Selection loses 63% of the answers retrieval delivered.*

**The obvious fix:** score sentences by cosine against the question instead of by shared
words. A cosine does not need a shared word.

## The measurement

| | accuracy | ceiling | selection loss | ms per answer |
|---|---|---|---|---|
| **word path** (default) | **0.250** | 0.675 | 0.63 | **16.1** |
| **semantic path** | **0.250** | 0.675 | 0.63 | 20.5 |

**Identical accuracy. +4.4 ms per answer (+27%).**

## The check that makes the null result mean something

**Wave 105's lesson: an unchanged measurement after a change is evidence about the change,
not about the world.** A silent `if` that never fires would produce exactly this table.

So the path was instrumented:

```
encode_one calls during compose: 49        (1 question + 48 candidate sentences)
answer chars:                    850
```

**The semantic path runs.** The null result is about the method, not about dead code — and
`tests/test_semantic_selection.py` pins both directions: the embedder **is** called with
`embedder=`, and **is not** called without it.

## Why it does not help

**The embedder cannot separate the sentences.** model2vec is the same embedder that scores
**0.725 recall@5** on chunk retrieval — it finds the right *document* most of the time and
still loses a third. Asked to rank 48 *sentences* from within those chunks, it is working at a
finer grain with the same discrimination, and the finer grain is harder.

**A weak ranker applied twice is not a strong ranker.** Retrieval already used this embedder
to pick the chunks; using it again to pick sentences inside them adds a second chance to make
the same mistake.

## What this rules out

| ruled out | why |
|---|---|
| "the word path is the bug" | the semantic path has the same accuracy, so the word matching is not what is losing the answers |
| "a bigger weight on the embedder" | it is the only signal in this path; there is no weight to turn |
| "cheaper is worse" | the semantic path is **slower and the same**, so it is strictly dominated |

## What is left, and it is a different problem

```
ceiling   0.675   the answer is in the retrieved text
accuracy  0.250   it is not selected
```

**Two paths fail identically, which means the failure is not in the *scoring* — it is in what
is being scored.** The composer picks *sentences*. For these questions the answer is often not
a sentence: it is a fact spread across two, or a phrase inside one, or a table cell.

**The next hypothesis is not a better scorer but a different unit** — and it is stated as a
hypothesis, because wave 125 has just shown that the obvious one was wrong.

## What this does not do

| limitation | why |
|---|---|
| a stronger embedder | the project has one, and swapping it would confound the measurement |
| sentence *merging* | a different unit, not a different score — a separate part |
| human-judged answers | still needs labels |
| turning the knob on | **it stays off**: same accuracy, 27% slower, strictly dominated |

## Checklist

- [x] the semantic path implemented and wired to `query.semantic_selection` (tested)
- [x] **measured in the real pipeline, not a harness** (wave 124's lesson)
- [x] **accuracy 0.250 → 0.250, latency 16.1 → 20.5 ms** (tested)
- [x] **the path verified to run — 49 encode calls** (tested), so the null result is real
- [x] the word path verified **not** to call the embedder (tested)
- [x] the knob **off by default**, with the reason
- [x] why it fails: a weak ranker applied twice is not a strong one
- [x] what is ruled out, and the next hypothesis — stated as a hypothesis
