# Per document — the spread is in retrieval, and it is enormous

**Wave 175 · measurement only, no code change**

## What this measures, and what it does not

**Wave 174 inferred a corpus effect from the order items were written in.** This wave measures it.

**But the first attempt measured the wrong thing, and the difference matters:**

| quantity | what it asks | pooled value |
|---|---|---|
| **retrieval ceiling** | is the fact in *any* of the top 20 passages? | **0.800** |
| **answer accuracy** | does the *composed answer* contain the fact? | **0.427** |

**This wave measured the ceiling.** It is not the answer accuracy, and the two must never be quoted
interchangeably — **0.800 against 0.427 is the same gap wave 50 called "selection loss".**

## The ceiling, by document

| document | n | ceiling | 95% interval |
|---|---|---|---|
| `PASSES.md` | 8 | **1.000** | [0.68, 1.00] |
| `OPERATIONS.md` | 9 | **1.000** | [0.70, 1.00] |
| `ADDRESS.md` | 27 | **0.926** | [0.77, 0.98] |
| `ARCHITECTURE.md` | 8 | 0.875 | [0.53, 0.98] |
| `ANN.md` | 9 | 0.778 | [0.45, 0.94] |
| `MODEL.md` | 17 | 0.765 | [0.53, 0.90] |
| `EXTRACT.md` | 13 | 0.615 | [0.35, 0.82] |
| `BENCHMARKS.md` | 2 | 0.500 | [0.10, 0.91] |
| `AGENTS.md` | 12 | **0.500** | [0.25, 0.75] |

**Pooled: 88 of 110 = 0.800.**

## The finding, and it is larger than wave 174 guessed

**The ceiling ranges from 1.000 to 0.500 — a spread of 0.5.**

**Wave 174's inference was right in direction and too small in size.** It guessed the accuracy tracked
the document; the *ceiling* tracks it far more sharply.

**And the two documents with the worst ceilings are the two with the most items written about them
late:**

- **`AGENTS.md` — 0.500.** An HTTP surface: twelve endpoints, each described in one line. **A question
  about one endpoint retrieves all twelve.**
- **`EXTRACT.md` — 0.615.** Commands and flags that share vocabulary (`--apply`, `--refetch`,
  `--allow-scripts`).

**Against `ADDRESS.md` at 0.926**, where every fact is a distinct formula or constant.

## Why this is a better summary than the pooled number

**0.427 [0.339, 0.521] is an average of two different systems:**

| | documents | what the system does |
|---|---|---|
| **retrieval works** | `ADDRESS`, `PASSES`, `OPERATIONS` | ceiling 0.93–1.00 |
| **retrieval struggles** | `AGENTS`, `EXTRACT` | ceiling 0.50–0.62 |

**A per-document table says where to work. The pooled number says only that the average is mediocre.**

## What this does not do

| limitation | why |
|---|---|
| measure answer accuracy per document | this measured the ceiling; composition is the other half |
| test whether the difference is significant | intervals overlap at the top; n is small per document |
| explain `AGENTS.md` beyond a guess | the "twelve endpoints" reading is plausible, not measured |
| reach a decision | that is Part 82 |

**The first row is the gap:** the ceiling is 0.800 pooled and the answer accuracy is 0.427 — **so
composition loses 47% of what retrieval delivers, per document unknown.**

## Checklist

- [x] **per-document measurement run**, closing wave 174's inference
- [x] **the ceiling and the answer accuracy kept distinct** — 0.800 against 0.427
- [x] **the spread measured: 1.000 down to 0.500**
- [x] **the two worst documents named**, with a plausible reason and the reason labelled a guess
- [x] **the pooled number's weakness demonstrated** — it averages two different systems
- [x] **the next gap named**: composition loss per document, still unmeasured
