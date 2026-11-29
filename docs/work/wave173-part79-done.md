# Part 79 complete — 86 items, ±0.10, and the convergence that was not one

**Wave 173 · `vrusha/eval_sets/answers.py`**

## Part 79 is done

**The target was 86 items for ±0.10. This is 86 items and ±0.103.**

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| wave 71 | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| wave 146 | 31 | 0.645 | [0.47, 0.79] | 0.32 |
| wave 169 | 45 | 0.578 | [0.433, 0.710] | 0.277 |
| wave 170 | 57 | 0.509 | [0.383, 0.634] | 0.251 |
| wave 171 | 69 | 0.507 | [0.392, 0.622] | 0.230 |
| **wave 173** | **86** | **0.465** | **[0.363, 0.570]** | **0.206** |

## The convergence was premature, and wave 171 said so

**Wave 171 wrote:**

> *"the bias is now exhausted — **likely** — one flat sample, **not proof**"*

**It was not proof.** Adding 17 items from `MODEL.md` moved the number **0.507 → 0.465**, a fall of
**0.042** — larger than the 0.002 that looked like convergence.

**One flat sample is not a plateau.** A series can pause and resume, and this one did.

## The series has now fallen five times in six samples

```
15 items   0.733
31 items   0.645
45 items   0.578
57 items   0.509
69 items   0.507   <- looked like the floor
86 items   0.465   <- it was not
```

**The fall from 0.733 to 0.465 is 0.268 — and every step came from adding items.**

## What Part 79 buys, and what it costs

| | |
|---|---|
| **the interval** | **±0.103**, which is what the part was for |
| **the number** | 0.465, down from 0.507 and from 0.733 |
| **what is now quotable** | *"0.465 [0.363, 0.570] on 86 verified facts"* |

**The honest reading: the system is weaker than any earlier sample suggested, and the estimate is now
tight enough to say so.**

## What this does not do

| limitation | why |
|---|---|
| prove 0.465 is the floor | five falls in six samples; the next batch could fall again |
| remove author bias | one author, one corpus, questions written by the person who knows the answers |
| reach ±0.05 | 0.206 wide; Part 80 needs ~340 items |
| explain the 46 misses | not analysed in this wave |

**The first row is now the live question.** Wave 171's error was calling a pause a floor; **this wave
must not repeat it by calling 0.465 a floor either.**

## Checklist

- [x] **86 items — Part 79's target met**
- [x] **interval ±0.103** — the width the part was written for
- [x] **the number fell to 0.465**, and the fall is recorded rather than smoothed
- [x] **wave 171's "convergence" corrected in plain words** — one flat sample is not a plateau
- [x] **the series recorded in full**, six samples
- [x] **no claim that 0.465 is the floor**
