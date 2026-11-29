# Which sentence gets quoted, and why

**One page. Every number has a wave and a report behind it. Nothing here is a claim without a
measurement.**

This is the result of parts 49–63: fifteen waves on one question — *given the right passage, does
the answer quote the right sentence?*

---

## The state, in four numbers

| | value | source |
|---|---|---|
| the answer is in a retrieved chunk | **0.675** | [50](work/v4-part-50-selection.md) |
| the answer comes out, on a verified fact set | **0.507** | [55](work/v4-part-55-facts.md), [171](work/wave171-convergence.md) |
| the answer comes out, 400-item identifier set | **0.195** | [57](work/v4-part-57-bigger-set.md) |
| the answer comes out, 1,259-item prose set | **0.149** | [62](work/v4-part-62-settled.md) |

**The four are not a progression — they are four different questions.** A verified fact set asks
"can it answer a well-posed question"; the mechanical sets ask "can it surface the specific thing a
section names". **The absolute numbers are not comparable; the comparisons within each set are.**

---

## The rule: three conditions for a signal to rank

A bonus that prefers some sentences over others helps only when **all three** hold.

### 1. It must fire on a minority of candidates

A bonus added to almost every candidate moves them **all** by the same amount, and a bonus that
moves everything changes no ranking.

| signal | fires on | effect | source |
|---|---|---|---|
| identifier, on documentation | **45%** | **works** | [58](work/v4-part-58-scope.md) |
| identifier, on Wikipedia | 0.1% | inert | [58](work/v4-part-58-scope.md) |
| prose facts (numbers, names), on Wikipedia | **92.7%** | inert | [59](work/v4-part-59-prose-signal.md) |
| year, on Wikipedia | 49.9% | **works** | [62](work/v4-part-62-settled.md) |
| year, on documentation | 1.1% | **inert — b=0, c=0** | [62](work/v4-part-62-settled.md) |

**The two inert cases fail for opposite reasons and the same rule:** one fires on nothing, one on
everything.

### 2. It must be what the question asks for

The identifier bonus works on documentation because **the questions ask for a setting**. The prose
set's questions do not ask for a year — and on 400 items the year bonus looked like a failure
(p = 0.16) until the set was large enough ([61](work/v4-part-61-falsified.md) → [62](work/v4-part-62-settled.md)).

### 3. It must not compete with a better signal

**The one condition that costs accuracy rather than merely failing to help.**

| proper-noun bonus on documentation | accuracy | b | c | p |
|---|---|---|---|---|
| off | **0.193** | — | — | — |
| on (0.5) | **0.138** | **32** | **10** | **0.0012** |

A capitalised name fires on **the same sentences** as the identifier bonus, and on sentences the
identifier bonus does *not* prefer — which are exactly the ones that do not answer the question.
**The weaker bonus dilutes the stronger.** ([63](work/v4-part-63-band-signal-can-hurt.md))

---

## The two defaults that survived

Both are on, both earned by evidence, both with the numbers in the config comment.

| default | value | effect | p |
|---|---|---|---|
| `query.identifier_bonus` | **0.5** | 0.117 → 0.195 | **< 0.0001** |
| `query.year_bonus` | **1.0** | 0.110 → 0.149 | **< 0.0001** |

**Everything else measured is off**, and the config comments say why:

| knob | value | reason |
|---|---|---|
| `semantic_selection` | `False` | same accuracy, 27% slower — **strictly dominated** ([51](work/v4-part-51-semantic.md)) |
| `answer_window` | `1` | window 3 gained one question out of forty ([52](work/v4-part-52-window.md)) |
| `prose_bonus` | `0.0` | fires on 92.7% of sentences, p = 1.00 ([59](work/v4-part-59-prose-signal.md)) |
| `proper_bonus` | `0.0` | **significant regression**, p = 0.0012 ([63](work/v4-part-63-band-signal-can-hurt.md)) |

---

## The measurement limits — read these before quoting any number

### 40 questions cannot resolve 0.025

A bootstrap over the 40-question set gives a **95% interval 0.275 wide**. Every comparison in
waves 51 and 52 was **inside** that interval. ([53](work/v4-part-53-noise.md))

| to resolve | questions needed |
|---|---|
| ± 10 points | **302** |
| ± 5 points | **1,210** |

### A null needs a power calculation

**Wave 61 read p = 0.16 at 400 items as a falsification of the density rule. It was wrong** — the
corpus could yield 1,259 items, and at that size the effect is p < 0.0001. ([62](work/v4-part-62-settled.md))

**Wave 52's error was the mirror image:** a null correctly dismissed as noise. **Both are the same
mistake — reading a p-value without asking what the test could have detected.**

### The keyword check understated the system

Waves 49–54 measured **0.250** with a keyword check. On a set of **verified facts** — every fact
checked to be present in its own document — the same system scores **0.507** on 69 items, converged. ([171](work/wave171-convergence.md))

**A correct answer phrased "throttled per host" scores zero against `rate, limit`.**

### A set built from a corpus rewards a bonus tuned on that corpus

Every mechanical set here is built from this project's own text. **The scope is measured**
([58](work/v4-part-58-scope.md)), **but it is a scope, not a generalisation.**

---

## What the training arc added, and what it closed

**Waves 157–164 tested whether a trained selector could improve this page's numbers. The record is
in [`training/TRAINING-RESULTS.md`](training/TRAINING-RESULTS.md). Four results bear on the rule above:**

| finding | the number |
|---|---|
| **IDF-weighted overlap beats raw overlap** | 0.370 → 0.444, but **b = 42** regressions and p = 0.076 — **rejected by the gates** |
| **restricted to near-ties, it is safe and useless** | b 42 → **5**, gain **+0.074 → −0.004** |
| **gating on confidence cannot work** | accuracy by band: **0.376 / 0.274 / 0.460** — errors in every band |
| **a leaked feature produced 0.620** | it was `fact in text` — **the label**, caught by a weight of 4.177 on one feature |

**The rule this page states — fire on a minority, be what the question asks for, do not compete — is
still correct, and the arc added a fourth condition it did not have:**

> **A second lexical signal has nowhere to fire.** The errors are diffuse across confidence bands, so
> no gate can put a signal where they are. **A model that scores every candidate does not need a gate**
> — which is the one direction left, and it needs more than 300 seconds of CPU per run.

---

## What is known to be weak

| | |
|---|---|
| **the answer layer** | **0.507** on 69 verified facts — **selection loses 63% of what retrieval delivers** |
| **prose answers** | 0.149 on 1,259 items — the year bonus helps and the system is still weak |
| **paraphrase** | a fact is a string; "per-host throttling" still fails it |
| **the graph** | a feature of *capitalised business prose* ([119](../docs/work/third-corpus-news.md)) |
| **extraction on uncased text** | finds nothing at all ([119](../docs/work/third-corpus-news.md)) |

---

## How to check any claim on this page

Every number is reproducible:

```bash
python -m bench.registry                     # every benchmark, with its numbers
python -m pytest tests/test_answer_facts.py  # the verified fact set
python -m pytest tests/test_identifier_set.py # the 400-item set
python -m pytest tests/test_density.py       # the density table
```

**The reports are in [`docs/benchmarks/`](benchmarks/); the work logs in [`docs/work/`](work/).**
Each says what was measured, what it cost, and **what it does not measure**.
