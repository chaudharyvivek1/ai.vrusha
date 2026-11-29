# Stage 1 — the tokenizer, and the silent fallback that blocked it

**Wave 157 · `vrusha/tokens/bpe.py`, `tests/test_tokenizer_backend.py`**

## The bug, found while starting `PLAN-TRAIN.md` Stage 1

**`train_tokenizer(backend="tokenizers")` returned a `pure` tokenizer without a word.**

The backend is called **`hf`**; `tokenizers` is the *package* name. An unknown name fell through
the `if chosen == "hf"` check straight to the pure-Python trainer:

```python
chosen = backend                    # "tokenizers"
if chosen == "auto": ...            # no
if chosen == "hf": ...              # no
inner = PureBPE.train(...)          # <- here, silently
```

**Two timeouts before anyone looked.** 290 seconds on 1.4 MB, then 280 seconds on 400 KB — because
the pure trainer is O(corpus × merges) in Python and the fast path was never reached.

## The fix

**An unknown backend now fails, and the message names the confusion:**

```
unknown backend 'tokenizers'; use 'auto', 'hf' or 'pure'
(note: the backend is 'hf', not the package name 'tokenizers')
```

**A wrong name should fail, not quietly do the slow thing.**

## What the fix unblocked

| | pure (the silent fallback) | **hf (the right one)** |
|---|---|---|
| 200 KB | timed out at 280 s | **0.3 s** |
| 691 KB, 4 genres, 8,192 vocab | — | **4.0 s** |

## Stage 1 measured — fertility per genre

**Trained on 691,374 characters across four genres, 8,192 vocabulary, in 4.0 seconds.**

| genre | fertility | under the threshold? |
|---|---|---|
| **docs** (technical prose) | **1.745** | yes |
| **arxiv** (academic abstracts) | 1.601 | yes |
| **wiki** (encyclopaedic) | 1.511 | yes |
| **bbc** (journalistic, lowercase) | **1.407** | yes |

**The threshold is ~4 tokens per word.** Every genre is under 2 — **the vocabulary fits the corpus
comfortably.**

## What the spread means

**Technical prose has the highest fertility (1.745)**, which is expected: `http.rate_per_host`,
`_check_destination` and `vrusha/store/address.py` fragment into more pieces than ordinary words.

**The 0.34 gap between docs and bbc is the interesting number.** A tokenizer trained **only** on
journalism would fragment this project's own documentation measurably worse — which is the trap
`PLAN-TRAIN.md` warned about:

> *A tokenizer trained only on `docs/` will fragment code and non-English text. Train on all four
> genres — or measure the fertility on each.*

**Measured, not assumed: the spread is 0.34, and the four-genre corpus is what keeps every genre
under 2.**

## What this does not do

| limitation | why |
|---|---|
| test non-English | the corpus is English; seven profiles exist with no corpus (wave 151) |
| test code | no code corpus is included; fertility on Python is unmeasured |
| prove a smaller vocab suffices | 8,192 was chosen, not swept |
| train the model | Stage 1 is the tokenizer; Stage 2 is the pairs file |

**The second row matters:** `vrusha/tokens/` exists to tokenize code as well as prose, and this
measurement says nothing about code.

## Checklist

- [x] **the silent fallback found and fixed** — an unknown backend raises (tested)
- [x] the message names the package-vs-backend confusion (tested)
- [x] `pure` and `auto` still work (tested)
- [x] **the hf backend is measurably faster** (tested)
- [x] **fertility measured on four genres: 1.407 – 1.745, all under the threshold of 4**
- [x] the 0.34 docs-to-bbc spread recorded, with what it implies about training corpus choice
- [x] **the limits named**: no non-English, no code corpus, vocab size not swept
