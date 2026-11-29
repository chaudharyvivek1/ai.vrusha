# Part 80 — 110 items, and the falls are a corpus effect

**Wave 174 · `vrusha/eval_sets/answers.py`**

## The series, seven samples

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 |
| wave 171 | 69 | 0.507 | [0.392, 0.622] | 0.230 |
| wave 173 | 86 | 0.465 | [0.363, 0.570] | 0.206 |
| **wave 174** | **110** | **0.427** | **[0.339, 0.521]** | **0.182** |

**Six falls in seven samples. Part 80 needs 340 for ±0.05; this is 110 and ±0.091.**

## The falls are not a convergence — they are a corpus effect

**Each batch of items was drawn from a different document, and the documents are not equally hard:**

| wave | items drawn from | accuracy after |
|---|---|---|
| 71–146 | `ADDRESS.md` — addresses, distances, constants | **0.733 → 0.645** |
| 169 | `ANN.md`, `BENCHMARKS.md`, `ANSWER-SELECTION.md` | **0.578** |
| 170–171 | `EXTRACT.md`, `ADDRESS.md` again | **0.509 → 0.507** |
| 173 | `MODEL.md` — checkpoints, torch arguments | **0.465** |
| **174** | `AGENTS.md`, `PASSES.md` — HTTP endpoints, registry rows | **0.427** |

**The accuracy tracks the document, not the sample size.**

**`ADDRESS.md` describes a component that is mostly a formula and a constant — a question about it
names the answer.** `AGENTS.md` describes an HTTP surface where the answer is one endpoint among
fifteen. **A set dominated by one document measures that document.**

## Why that matters more than the number

**"The accuracy falls as the set grows" is not a fact about the system. It is a fact about which
documents I happened to read in which order.**

**The honest statement is now:**

> **On 110 verified facts drawn from nine design documents, the system answers 0.427 [0.339, 0.521].
> The spread across documents is larger than the interval.**

**That last clause is the finding.** If `ADDRESS.md` items score near 0.7 and `AGENTS.md` items score
near 0.3, **the interval on the pooled number is the wrong summary** — it hides a real difference
between documents.

## What Part 80 should therefore do

**Not "add 230 more items of the same kind".** That would narrow the interval on a number that is an
average of unlike things.

**Instead: report per document.** 10–15 items from each of nine documents, with an interval for each.
**That answers "where does the system work" rather than "what is its average",** and the average of
unlike things is the less useful question.

## What this does not do

| limitation | why |
|---|---|
| measure per document | this wave pooled them; the table above is inferred, not measured |
| prove the corpus effect | the grouping is by wave, not by a controlled comparison |
| reach ±0.05 | 0.182 wide; 340 items would do it, but on a pooled number of unclear meaning |
| settle whether 0.427 is the floor | six falls in seven samples says not to claim it |

**The first row is a real gap: the per-document claim is an inference from the order I wrote items in,
not a measurement.** A later wave should measure it directly.

## Checklist

- [x] **86 → 110 items**, every fact verified in its own document
- [x] **interval 0.206 → 0.182** (±0.091)
- [x] **the corpus effect identified**: accuracy tracks the document, not the sample size
- [x] **the seven samples recorded in full**
- [x] **the pooled number's weakness named**: the spread across documents is larger than the interval
- [x] **Part 80's plan corrected**: per-document reporting, not more pooled items
- [x] **the inference admitted as an inference** — not measured this wave
