# Stage 5 — the tiebreak, and the conclusion it forces

**Wave 162 · `docs/work/stage5-tiebreak.md`**

## The design Stage 4 asked for

Gate 3 rejected IDF overlap with **b = 42** — 42 questions made worse. The work log named the fix:

> *Apply IDF only on near-ties, so `b` can reach 0.* **A change that only fires on near-ties cannot
> break a clear win.**

**This wave built it:** cosine orders the passages; **within any group whose cosine is within 5% of
the group's best, IDF reorders.** A clear cosine winner is never displaced.

## The result

| ranker | recall@5 | b | c | p |
|---|---|---|---|---|
| cosine | **0.370** | — | — | — |
| **IDF as a full reranker** (wave 161) | 0.444 | **42** | 61 | 0.076 |
| **IDF as a tiebreak** | **0.366** | **5** | 4 | 1.00 |

**The design worked exactly as intended — `b` fell from 42 to 5 — and the gain fell with it.**

**+0.074 became −0.004.** Nine questions changed; five broke, four fixed.

## What that means, and it is the sharpest result of this arc

**Restricting IDF to near-ties removed 88% of the damage and 100% of the benefit.**

> **IDF's signal is in the questions where it *disagrees* with cosine — and those are the same
> questions where it is wrong as often as right.**

**Where cosine is uncertain, IDF is also uncertain.** The two signals do not complement each other;
they fail on the same questions.

**That is the answer to the question the whole training arc asked.** Not "is IDF better than cosine",
but **"is there a second signal that is right where cosine is wrong"** — and this measurement says
**no, not this one.**

## The three results, together

| design | accuracy | b | verdict |
|---|---|---|---|
| IDF full rerank | **0.444** | 42 | **rejected** — a trade, p = 0.076 |
| IDF tiebreak | 0.366 | **5** | **safe and useless** — p = 1.00 |
| cosine alone | 0.370 | — | the baseline that survives |

**A signal can be made safe by restricting where it fires. It cannot be made useful that way.**

## What would still change the answer

| lever | why it is different |
|---|---|
| a **second corpus** | this is 257 questions over 28 documents |
| a **cross-encoder** | it learns features rather than being given four |
| **more questions** | 1,496 for ±5 points; p = 0.076 could resolve either way |
| a signal that **fires where cosine is confident** | the opposite of a tiebreak — untested |

**The fourth is the one this result points at.** If IDF is only informative where cosine is
*uncertain*, then a signal that fires where cosine is *confident* would be a different kind of
evidence — and nobody has tested whether one exists.

## What this does not do

| limitation | why |
|---|---|
| prove no complement exists | one signal, one corpus, 257 questions |
| tune the margin | 5% was chosen, not swept |
| measure cost | the tiebreak adds one pass; not timed |
| pass the gates | gate 1 (p = 1.00) and gate 2 both still fail |

## Checklist

- [x] **the design built**: IDF reorders only within a 5% cosine band (tested by the measurement)
- [x] **b fell from 42 to 5** — the design worked exactly as gate 3 demanded
- [x] **the gain fell with it**: +0.074 → −0.004, p = 1.00
- [x] **the conclusion stated**: the two signals fail on the same questions
- [x] **the next question named**: a signal that fires where cosine is *confident*, untested
- [x] **not claimed as success** — safe and useless is still useless
