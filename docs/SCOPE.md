# Scope — what this can win at, and what it cannot

**Written 2026-12-23.** This document exists because a plan with a false target
does not fail loudly. It spends eight thousand hours and reports progress the whole
way. So the target is written down here, with the arithmetic, and the parts that
are not achievable are named as not achievable.

---

## 1. The premise that has to be corrected

> "Beat ChatGPT, Claude and every AI platform, on a CPU-only local device."

That is not reachable by any choice of programming language, framework, database,
operating system or API. **The gap is not software, so software cannot close it.**

The arithmetic, which is the whole argument:

| | frontier model | this project |
|---|---|---|
| parameters | ~10¹² (public estimates for GPT-4-class MoE) | 3.5 × 10⁷ |
| training compute | ~10²⁵ FLOP | ~10¹⁷ FLOP, generously, over a year of hourly runs |
| inference hardware | thousands of accelerators | 2 cores, no GPU |

**Parameters: ~30,000× smaller. Training compute: ~10⁸× less.** A new language
changes the constant in front of the exponent. Rust instead of Python might buy
2–3× on a hot loop. It cannot buy 10⁴. Neither can a new framework, a new database,
or a new file format, because none of them creates FLOPs or tokens of training data.

Writing that goal into `meta` would make every future hour chase it. So it is not
written there, and this document says why.

---

## 2. Where a small local model genuinely wins

Not by being better in general. By competing on axes where the frontier model is
not in the race at all:

| axis | why the local model wins |
|---|---|
| **your data** | a frontier model has never read your corpus. Retrieval plus a 35M composer can beat it on questions about *your* documents, because it is the only one that has read them. |
| **cost** | zero marginal. Runs 24/7 for the price of the electricity. |
| **privacy** | nothing leaves the device. For medical, HR, legal or financial material that is not a feature — it is the requirement, and no API can meet it. |
| **latency** | no network hop. ~2 s locally against 3–8 s round trip. |
| **offline** | a plane, a village, a hospital basement, a factory floor. |

**The winning claim is narrow and true:** *for your corpus, on your machine, with
nothing leaving it, at zero cost, this answers better than a general model that has
never seen your data.* That is a real product. "Better than GPT-4 at everything" is
not, and chasing it is how the real one gets abandoned.

---

## 3. The target, stated so it can fail

**Beat the extractive baseline on the repo's own answer sets** — 0.149 on 1,259
prose questions, 0.168 on 400 identifier questions — **with a non-overlapping 95%
interval**, and **refuse ≥ 90% of unanswerable questions** while refusing ≤ 10% of
answerable ones.

That is measurable today, it is reachable, and it would be a genuine result. Every
number goes into `06-metrics/` with `n` and an interval.

**Not a target:** general-knowledge parity with a frontier model. Not reachable
here, and stating it as a goal would poison the queue.

---

## 4. What "the ecosystem" can honestly be

Each of these is a real capability, and each is a *retrieval plus composition*
product rather than a frontier-model replacement:

| domain | what it actually is |
|---|---|
| **chat** | conversation over your own corpus, with citations and an address per source |
| **research (medical, space, chipset, HR, engineering)** | a private literature assistant: find, quote, compare, cite. It does not *do* the research; it removes the reading hours. |
| **coding** | completion and explanation inside your repo's conventions, on your machine. Not a frontier coder, and useful anyway. |
| **video / dubbing** | the transcription and translation half is real and already available (Sarvam speech models). The editing half is a product built on it, not a model. |
| **startup / dev research** | the same retrieval engine pointed at a different corpus. |

**What it cannot be:** a system that performs chipset design, conducts medical
research, or invents technology. It can read the literature faster than a person
and it can be trusted with material that must not leave the building. That is the
honest product, and it is worth building.

---

## 5. The freedoms you granted, and how they are used

You said: change the language, the framework, the OS, the database, the API path —
anything, as long as the target is reached. That is the right instinct, and it is
now a mechanism rather than a permission:

**Every change of approach is recorded, with the measurement that justified it.**

```bash
python -m brain task escalate --slug m2-tokenizer \
  --why "pure-python BPE is 40 minutes on 10M chars, and the hour is 55" \
  --next "train the BPE once and cache the merges to a file"
```

- **Changing language or framework: allowed**, when a measurement says the current
  one is the bottleneck. The measurement goes in the `why`.
- **Writing our own programming language: allowed**, but only for a bottleneck a
  library cannot fix. A small DSL for the address and query layer is plausible. A
  general-purpose language is not, and would cost a year to reach parity with
  Python for no gain in FLOPs.
- **Changing OS, database or API path: allowed** and often the cheapest win — the
  `vrusha/doctor.py` finding is the model: `tokenizers` was an optional extra
  mislabelled as required, and one word fixed a red suite.

**What is forbidden is the third identical attempt.** A task retried with the same
approach is not a retry, it is the same failure again, and the hour spent on it is
gone. `docs/LANES.md` and `docs/MASTER-PROMPT.md` both say so, and
`brain/queue.py::escalate` is the mechanism.

---

## 6. How this document gets changed

It does not get quietly abandoned. If a claim in §1 or §3 turns out to be wrong, a
task argues it with evidence, the builder writes the change here in the same commit
as the evidence, and the diff is the argument. **A plan that cannot be edited is a
plan nobody can correct; a plan that is edited without evidence is a wish.**
