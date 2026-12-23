# The model — a specification, not a wish

Vrusha is the retrieval half and stays as the reference. This directory is the
model, and it is new. The contract is this file: if a change contradicts it, the
change needs a paragraph here first.

---

## 1. The constraint, stated once

| | |
|---|---|
| compute | CPU only, no GPU, 2 cores |
| memory | ~2 GB usable |
| budget | one hour per work item |
| deployment | a phone, a laptop, and a workstation with a small GPU |

A model that does not run on the first two is not a model for this project. That
single constraint decides the architecture, the tokenizer, the training loop and
the benchmarks.

---

## 2. What the model is for

**Not recall.** The store already answers "what does the pricing page say" — it has
done since before any model existed, with citations and addresses. A 35M model
cannot hold a corpus; training it to try produces the classic small-model failure:
it memorises a little of everything and answers nothing well.

**Composition and refusal.** Given retrieved passages, produce an answer that is
supported by them, or say it is not there. That is the part retrieval cannot do,
and it is small enough for a small model.

```
   question ──> store (retrieval, no model) ──> passages + addresses
                                                     │
                                        model: compose or refuse
                                                     │
                                            answer + citations
```

This is also why the model is worth training at all: the extractive baseline
scores 0.149 and 0.168 on the repo's own answer sets, and it cannot refuse.

---

## 3. Architecture

Decoder-only transformer. Every choice below is made for CPU inference, not for a
leaderboard.

| part | choice | why |
|---|---|---|
| norm | RMSNorm, pre-norm | one pass, no mean, cheaper than LayerNorm on a CPU |
| position | RoPE | no position table to store, and it extrapolates better than learned |
| attention | grouped-query, 4 query heads per KV head | the KV cache is the memory cost at inference; GQA cuts it 4× |
| MLP | SwiGLU, 8/3 expansion | the quality-per-parameter this size needs |
| embeddings | tied input/output | a third of the parameters at 8M, and it works at this scale |
| activation | fp32 training, int8 inference | fp32 on CPU is exact; int8 is what makes 2 GB work |
| dropout | 0.0 | one pass over the data; there is no epoch to regularise against |

### The three presets

| preset | layers | d_model | heads | params | context | target device |
|---|---|---|---|---|---|---|
| `tiny` | 6 | 256 | 4 | ~8M | 1024 | phone, 2 GB RAM |
| `small` | 12 | 512 | 8 | ~35M | 2048 | laptop |
| `base` | 16 | 640 | 8 | ~90M | 4096 | workstation, small GPU |

**One checkpoint, three deployment shapes.** Quantisation is a post-training step,
not a second model: fp32 for training, int8 for the 2 GB tier, and the same file
serves a large GPU at batch 32.

---

## 4. Tokenizer

Byte-level BPE, **vocab 8,192**, trained on the harvested corpus.

- **Byte-level, so there is no UNK token.** Any input round-trips exactly. A
  tokenizer that can fail on an unseen character is a failure mode that appears
  once a year in production and never in a test.
- **8,192, not 32,000.** The embedding table is `vocab × d_model`. At d_model 256
  that is 2.1M parameters — a quarter of the model — and a bigger vocabulary buys
  compression the small model cannot use.
- **The acceptance test is a round-trip:** decode(encode(x)) == x on 100,000 bytes
  of held-out text, byte for byte.

---

## 5. Data

| stage | rule |
|---|---|
| source | the addressed store, so every training chunk has an address and a licence |
| split | fixed held-out set, chosen by seed, **never** in the training shard |
| shards | 100 MB maximum, tokenised once, memory-mapped |
| reproducibility | a seed and a manifest; the same seed rebuilds the same shard |

**The held-out split is the benchmark.** If it is ever contaminated the numbers are
worthless, and contamination is not visible in a loss curve — it is visible in a
hash. The manifest records the hash of the held-out set and the training run
records the manifest it used.

---

## 6. Training

One pass. Gradient accumulation to reach an effective batch the RAM can hold.
AdamW, cosine decay with warmup, gradient clipping at 1.0.

**Checkpoint every N steps, and resume by default.** The hour is the unit of work,
so a training run that cannot resume is a training run that cannot be scheduled.
A checkpoint carries the step, the optimiser state, the RNG state and the manifest
hash — without the manifest hash it is not reproducible.

---

## 7. The benchmark suite, and why it is these three

No leaderboard. `docs/MASTER-PLAN.md` Part A established that OSWorld-Verified,
WebArena, GAIA and τ²-bench sit at or above the human baseline in late 2026, and
that SWE-bench Verified is contaminated. A score on a saturated set measures the
set.

| # | measurement | how | pass |
|---|---|---|---|
| 1 | answer accuracy | 1,259 prose questions and 400 identifier questions, 95% interval | beats 0.149 / 0.168 with a non-overlapping interval |
| 2 | refusal | questions the store cannot support | ≥ 90% refused; ≤ 10% of answerable ones refused |
| 3 | cost | tokens/second and peak RSS on 2 cores | ≥ 20 tok/s, RSS < 1.5 GB at int8 |

Every row in `06-metrics/` carries `n`, `ci_low`, `ci_high`. A number without an
interval was written by something that skipped the constraint in `brain/schema.sql`.

---

## 8. What is out of scope, and stays out

- **No GPU training path.** One code path, the one that runs here.
- **No fine-tuning of a downloaded checkpoint.** This is a from-scratch model; a
  fine-tune of somebody else's weights would answer the wrong question.
- **No chat template, no RLHF, no tool use.** Compose or refuse, from passages.
- **No parameter count above 90M.** Above that it stops being a model for the
  devices this project is for.

---

## 9. The first task, and what "done" means for it

`m4-train-8m`: train the `tiny` preset for 40 steps on the shard, on CPU.

Done means all five, not four:

1. `python -m pytest tests/ -q` passes;
2. the loss at step 40 is below the loss at step 10, and both are recorded as
   metrics with their step count;
3. the checkpoint reloads and generates 20 tokens without error;
4. peak RSS is recorded, because the target machine has 2 GB;
5. the checkpoint is on Drive, not in git.
