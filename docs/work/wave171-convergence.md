# Part 79 (cont.) — 69 items, and the number stops falling

**Wave 171 · `vrusha/eval_sets/answers.py`**

## The series, five samples

| | items | accuracy | 95% interval | width | change |
|---|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 | — |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 | −0.088 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 | −0.067 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 | −0.069 |
| **wave 171** | **69** | **0.507** | **[0.392, 0.622]** | **0.230** | **−0.002** |

**Four drops, then a flat.**

## What that means, and wave 170 said it could not know it

**Wave 170's own limit was:**

> *This wave cannot say where the number stops. It can only say it has not stopped yet.*

**Now it has.** **0.509 → 0.507 is a change of one half of one question** (35 correct of 69 against 29
of 57). **The series has levelled off at approximately 0.51.**

| claim | status |
|---|---|
| the true accuracy is near 0.5 | **supported** — five samples converge there |
| the first fifteen items were biased high | **confirmed** — 0.733 against a converged 0.507 |
| the bias is now exhausted | **likely** — one flat sample, not proof |

## The headline, corrected

**The README carried `0.733` for over a hundred waves.** The converged number is **0.507 [0.39, 0.62]**.

**That is a fall of 0.226 — and every step of it came from adding items, not from changing code.** No
regression caused it. **The set was measuring itself.**

## The bias, named once more

**The items written first are the easiest**, because they are the ones that come to mind — and the ones
that come to mind are the ones a person already knows the system answers. **Each addition was drawn
from the harder remainder, until there was no easy remainder left.**

**That is why the curve has the shape it does:** steep while easy items remained, flat once they ran
out.

## What this does not do

| limitation | why |
|---|---|
| prove 0.51 is the truth | one flat sample; the next 17 items could move it |
| remove author bias | one author, one corpus, and the *questions* are still written by the person who knows the answers |
| reach ±0.10 | 0.230 wide; Part 79 needs 86 items for ±0.20, and ~340 for ±0.05 |
| explain the 35 misses | not analysed in this wave |

**The second row is the deepest limit of the whole method.** A set written by one author from one
corpus, about a system that author built, **will converge — on that author's blind spot as much as on
the truth.**

## Checklist

- [x] **57 → 69 items**, every fact verified in its own document
- [x] **the series levelled: 0.509 → 0.507**
- [x] **the interval 0.251 → 0.230**
- [x] **the convergence point stated**: approximately 0.51
- [x] **the headline corrected**: 0.733 → **0.507**, a fall of 0.226 from adding items alone
- [x] **the curve's shape explained**: steep while easy items remained, flat once they ran out
- [x] **the deepest limit named**: one author's blind spot converges as readily as the truth
