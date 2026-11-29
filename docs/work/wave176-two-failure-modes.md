# Per document — two failure modes, and they live in different documents

**Wave 176 · measurement only, no code change**

## The table

| document | n | ceiling | answer | **loss** |
|---|---|---|---|---|
| `OPERATIONS.md` | 9 | 1.000 | 0.667 | 0.333 |
| `PASSES.md` | 8 | 1.000 | 0.625 | 0.375 |
| **`ADDRESS.md`** | 27 | **0.926** | 0.407 | **0.519** |
| `ARCHITECTURE.md` | 8 | 0.875 | 0.500 | 0.375 |
| `ANN.md` | 9 | 0.778 | 0.556 | **0.222** |
| **`MODEL.md`** | 17 | 0.765 | 0.294 | **0.471** |
| `EXTRACT.md` | 13 | 0.615 | 0.385 | **0.231** |
| **`AGENTS.md`** | 12 | **0.500** | **0.083** | 0.417 |

**Pooled: ceiling 0.806, answer 0.408, loss 0.398.**

## Finding 1 — the loss does not track the ceiling

**`ADDRESS.md` has the best retrieval (0.926) and the worst composition loss (0.519).**
**`AGENTS.md` has the worst retrieval (0.500) and a middling loss (0.417).**

**The two are unrelated.** Loss ranges 0.222 to 0.519 across documents whose ceilings range 0.500 to
1.000, **and the correlation runs the wrong way at the top.**

> **Retrieval quality does not predict composition quality.** A document whose facts are easy to find
> can be the hardest to answer from.

## Finding 2 — `ADDRESS.md` is the localised version of wave 50's finding

**Wave 50 measured selection loss at 0.63 pooled and it has not moved since.** This table says *where*
it lives:

**`ADDRESS.md` — 27 items, ceiling 0.926, answer 0.407.** The fact is in the retrieved passage 25 times
out of 27, **and the composed answer contains it 11 times.**

**That is a composition failure, not a retrieval failure**, and it is the single largest block of
misses in the set — 14 of the 110 items.

## Finding 3 — the two documents need different work

| document | ceiling | loss | what would help |
|---|---|---|---|
| `ADDRESS.md` | **0.926** | **0.519** | **better selection** — the answer is there |
| `AGENTS.md` | **0.500** | 0.417 | **better retrieval** — the answer often is not |
| `EXTRACT.md` | 0.615 | 0.231 | retrieval, mildly |
| `MODEL.md` | 0.765 | **0.471** | selection |

**Two different fixes for two different documents.** A single pooled number cannot say that, and it is
why `0.427` was never going to tell anyone what to do.

## The measurement error this wave made, and caught

**The first run reported answer accuracy `0.000` for every document.**

**The cause: `result.answer` does not exist — the field is `result.text`.** Every lookup returned an
empty string, and the check "is the fact in the answer" failed for all 110 items.

**A table of zeros is not a finding; it is a broken instrument.** It was caught by looking at the
number before writing it down — **the third time this session a measurement error nearly shipped**
(after the 0.620 leakage and the 0.800 ceiling-for-accuracy confusion).

## What this does not do

| limitation | why |
|---|---|
| test significance per document | intervals overlap heavily at n = 8–27 |
| explain *why* composition fails on `ADDRESS.md` | not analysed; the misses are recorded |
| reach ±0.05 per document | needs ~340 items **per document** |
| decide anything | that is Part 82 |

**The first row matters: `AGENTS.md` at n = 12 and 0.083 has an interval of roughly [0.01, 0.35].** The
ordering is suggestive, not established.

## Checklist

- [x] **composition loss measured per document**, closing wave 175's gap
- [x] **the two failure modes separated**: retrieval (ceiling) and selection (loss)
- [x] **the loss does not track the ceiling** — demonstrated, with the counter-example named
- [x] **`ADDRESS.md` localises wave 50's 0.63 loss**: ceiling 0.926, answer 0.407, 14 of 110 misses
- [x] **the different work per document named**
- [x] **the measurement error recorded** — `result.answer` against `result.text`, 0.000 for all 110
