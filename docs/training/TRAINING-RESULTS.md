# The training record — seven stages, four findings, one next step

**Waves 157–163.** Everything below is measured; every number has a work log behind it.

---

## The target, set before the work started

```
current:  0.149  [0.13, 0.17]   on 1,259 questions
to beat:  > 0.17                with a non-overlapping interval
```

**Nothing in this record beat it.** That is the first honest sentence of the page.

---

## What each stage produced

| wave | stage | what was built | **what it measured** |
|---|---|---|---|
| **157** | 1 · tokenizer | trained on 4 genres, 8,192 vocab | **fertility 1.407 – 1.745** — all under the threshold of 4 |
| **158** | 2 · pairs | 8,000 rows from 400 questions | **ceiling 0.500** — half the questions have no positive in the window |
| **159** | 3 · reranker | 4 features, logistic, split by question | **0.225 → 0.235** — noise |
| **160** | 3b · features | added IDF and a leaked one | **0.620 was fake**; the honest number is **0.290** |
| **161** | 4 · gates | all five gates | **rejected** — p = 0.076, b = 42 |
| **162** | 5 · tiebreak | IDF only within a 5% cosine band | **b 42 → 5**, gain **+0.074 → −0.004** |
| **163** | 6 · confidence | accuracy by confidence band | **0.376 / 0.274 / 0.460** — errors in every band |

---

## The four findings

### 1. A fake result was caught before it shipped

**Stage 3b produced 0.225 → 0.620, +0.395.** The feature was `fact in text` — **which is the label.**

```
weights [cos, raw_overlap, idf_overlap, has_fact, length]
        [0.004, -0.012, -0.009, 4.177, 0.052]
```

**A weight of 4.177 on one feature and ~0.01 on every other.** A real signal spreads; a leaked one
dominates and the rest go to zero. **The tell is in the weights, before anyone checks the accuracy.**

### 2. The second signal fails where the first one does

**IDF overlap beats cosine by 0.074 when it reranks everything** — and by **0.00** when restricted to
near-ties. Restricting removed 88% of the damage and **100% of the benefit.**

> **The two signals do not complement each other; they fail on the same questions.**

### 3. A signal can be made safe by restricting where it fires; not useful

| design | accuracy | b | verdict |
|---|---|---|---|
| IDF everywhere | **0.444** | 42 | rejected — a trade |
| IDF on near-ties | 0.366 | **5** | safe and useless |
| cosine alone | 0.370 | — | the baseline that survives |

### 4. Gating cannot work, because the errors are diffuse

| confidence band | accuracy |
|---|---|
| low | **0.376** |
| middle | **0.274** |
| high | **0.460** |

**Cosine is right 38% of the time where it is least confident.** A gate on low confidence would fire
where the answers are already mostly correct among the uncertain ones.

> **Confidence does not isolate the errors, so no gate can put a second signal where they are.**

---

## The one next step

**A model that scores every candidate does not need a gate.**

That is the whole conclusion. Gating fails because the errors are diffuse; a cross-encoder **scores
all 20 passages with learned features** and never has to decide where to fire.

**It is the only direction this record leaves open, and it needs one thing this environment does not
have: more than 300 seconds of CPU per run.**

| what it needs | why |
|---|---|
| torch + a pretrained cross-encoder | 22M parameters; CPU training does not fit in a 300 s call |
| the pairs from stage 2 | **already built** — 3,800 hard rows |
| the five gates from stage 4 | **already built** — and they have already rejected two candidates |
| ~1,500 questions for ±5 points | the arithmetic from wave 53 |

**Everything except the training time is ready.**

---

## What this record does not claim

| not claimed | why |
|---|---|
| that no improvement is possible | two candidates were rejected at n = 256; p = 0.076 is close |
| that a cross-encoder will work | it has never been trained here |
| that the 0.149 target is right | it is the current pipeline, not a good number |
| that the tokenizer helps accuracy | fertility was measured; its effect on accuracy was not |

**The second row is the important one.** This record does **not** say the model idea is wrong. It says
**every cheap version of it has been tried and failed, and the expensive one has not been tried.**

---

## The state, in one line

**7 stages · 1 bug fixed · 1 fake result caught · 2 candidates rejected by the gates ·
4 findings · 0 improvements · and one direction left that needs a longer training window than this
environment allows.**
