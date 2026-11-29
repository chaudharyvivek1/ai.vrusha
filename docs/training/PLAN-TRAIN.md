# PLAN-TRAIN — how to train a model on this

**The target is written down before the training starts:** beat **0.149 [0.13, 0.17]** on 1,259
questions. A model that scores 0.16 has beaten nothing.

**And the verified-fact set converged at 0.507 on 69 items** (wave 171) — the 0.645 it used to quote
was a 31-item sample of the easiest questions. **A trained selector should be judged against 0.507 on
that set, not against the number this plan was written with.**

## What is already here, and what it can train

| component | state | can it be trained? |
|---|---|---|
| `vrusha/tokens/bpe.py` | **byte-level BPE, works** | **yes** — a tokenizer is trainable now |
| `vrusha/generate/model.py` | a tiny LM, **needs torch** | yes, on CPU, slowly |
| `vrusha/store/embed.py` | model2vec or hash | **no** — inference only |
| `vrusha/generate/train.py` | a loop exists | yes, with torch |

**The honest position: this repository can train a tokenizer today and a tiny LM with torch
installed. It cannot train an embedder or a reranker.**

## Stage 0 — decide what the model is for

**Three different products, three different trainings.** Pick one; they do not compose.

| the product | the training | the metric it moves |
|---|---|---|
| **A. a better embedder** | contrastive, on (question, passage) pairs | recall@5 0.725 |
| **B. a better answer selector** | a cross-encoder, on (question, sentence, correct?) | accuracy 0.149 |
| **C. a generative answerer** | a small LM, on (question, answer) pairs | accuracy, by human check |

**Recommendation: B.** It is the layer that loses 63% of what retrieval delivers, wave 142 showed a
general model fails on this corpus, and the training data is **already in the repository** — the 400
identifier questions and 1,259 prose questions have (question, document, fact) triples.

## Stage 1 — the tokenizer (trainable today, no torch)

```bash
vrusha dataset --dir ./docs --out ./data/tokenizer-corpus.txt
vrusha train --stage tokenizer --input ./data/tokenizer-corpus.txt \
             --vocab 32000 --out ./data/tokenizer.json
```

**What to measure:** fertility — tokens per word. **Above ~4 means the tokenizer does not fit the
corpus.** The `vrusha doctor` command reports this.

**The trap:** a tokenizer trained only on `docs/` will fragment code and non-English text. **Train on
all four genres** — `docs/`, wiki-companies, arxiv, bbc-news — or measure the fertility on each.

## Stage 2 — the training set (this is the work)

**The repository has 1,659 (question, document, fact) triples and zero (question, answer) pairs.**

| set | items | has | missing |
|---|---|---|---|
| `answers.py` (verified facts) | **31** | question, document, fact | — |
| `identifiers.py` (400) | **400** | question, document, fact | — |
| `quantity.py` (600) | **600** | question, document, fact | — |
| `prose_facts.py` (1,259) | **1,259** | question, document, fact | — |
| **answer labels** | **0** | — | **everything** |

**A cross-encoder (product B) trains on positives from these sets and negatives from the retrieved
passages that were wrong.** That is a ranking problem, and **the negatives are free** — they are what
retrieval already returned.

```python
# the shape of the training row this repository can produce today
{"question": "what does the documentation say about domains?",
 "positive": "vrusha/store/address.py is where the address code lives",
 "negatives": [<the 19 other passages retrieval returned>],
 "label": 1}
```

**Estimated: ~30,000 rows from the existing sets, with no new labelling.**

## Stage 3 — the training

```bash
# product B: a cross-encoder, 22M parameters, CPU-feasible
vrusha train --stage cross-encoder \
             --train ./data/pairs-train.jsonl \
             --valid ./data/pairs-valid.jsonl \
             --base Xenova/ms-marco-MiniLM-L-6-v2 \
             --epochs 3 --batch 16 --out ./data/cross-encoder.onnx
```

**Why that base model:** it is the one wave 142 measured and it **failed** — 0.733 → 0.333, p=0.041 —
because it has no domain knowledge. **Fine-tuning it on this corpus is the cheapest way to test
whether the failure was the model or the domain.**

## Stage 4 — the gate (do not skip this)

**A trained model is a claim, and the claim is tested the same way every other change is:**

| gate | the number that must move |
|---|---|
| **1. the paired test** | McNemar against the current pipeline on the **same** questions |
| **2. the interval** | the new number's interval must not overlap the old one |
| **3. the regression set** | no question that was right may become wrong |
| **4. the cost** | latency and memory recorded beside the accuracy |
| **5. the honest column** | what it does **not** do, written before anyone asks |

**A model that passes 1 but fails 3 is a trade, not an improvement.** Wave 51's semantic selection
fixed 4 questions and broke 4 — that is what failing gate 3 looks like.

## Stage 5 — what "done" looks like

| | |
|---|---|
| the number | **> 0.17** on 1,259 questions, interval not overlapping [0.13, 0.17] |
| the regression | **b = 0** — no question that was right becomes wrong |
| the cost | recorded: ms per answer, model size, RAM |
| the scope | which corpora it was trained on, and which it was not |
| the artifact | a model card: what it is, what it was trained on, what it cannot do |

## What this plan does not promise

| not promised | why |
|---|---|
| a model better than a general LLM | the target is the **current pipeline**, not GPT-4 |
| training without torch | the tiny LM needs it; the tokenizer does not |
| training an embedder | no contrastive infrastructure here |
| a human-quality answerer | no answer labels exist |
| beating 0.149 cheaply | wave 142 tried the obvious model and it lost by 0.4 |

## The order

```
0. pick the product (recommend B)
1. train the tokenizer, measure fertility on 4 genres
2. build the pairs file from the existing 1,659 triples   ← the work
3. fine-tune the cross-encoder that already failed
4. run the 5 gates
5. write the model card
```
