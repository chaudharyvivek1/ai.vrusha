# The benchmark landscape, and which of it this project can use

The public benchmark suite for AI models, organised the way the field organises it —
**and, for each, what `vrusha` can actually do with it.** That second column is the point:
a list of benchmarks nobody can run is a reading list, not a plan.

**The rule this project has held since `MASTER-PLAN.md`:** *datasets, not leaderboards.*
A published score is not a target, because the suites are saturated or contaminated. A
published **dataset** is usable, because it is queries and judgements somebody else made.

## 1. General LLM

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| MMLU | knowledge across 57 subjects | **nothing** — needs a generative model |
| MMLU-Pro | advanced academic knowledge | nothing — same |
| GPQA Diamond | expert scientific reasoning | nothing — same |
| BIG-Bench Hard | complex reasoning | nothing — same |
| HELM | overall language performance | **borrow its method** — many scenarios, one table, costs reported |
| Chatbot Arena | human preference | nothing — needs voters |
| MT-Bench | multi-turn conversation | nothing — no generation |
| IFEval | instruction following | **partly** — `safety.py` detects instructions; nothing follows them |
| EQ-Bench | emotional intelligence | nothing |
| LiveBench | fresh evaluation | **borrow its method** — the corpus is refreshed, which `bench/registry.py` does not |

## 2. Coding

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| HumanEval / HumanEval+ | Python generation | nothing — no code generation |
| MBPP | basic programming | nothing |
| SWE-bench / Verified | real software engineering | nothing |
| LiveCodeBench | competitive programming | nothing |
| Codeforces | algorithmic | nothing |
| Aider Polyglot | multi-language coding | nothing |
| BigCodeBench | complex coding | nothing |
| Terminal-Bench | command-line tasks | **partly** — the tools layer can run a script; nothing generates one |

## 3. Mathematics and reasoning

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| GSM8K | grade-school maths | **the canonicaliser only** — `mathquery` reads a formula, never solves it |
| MATH | competition maths | nothing |
| AIME / AMC | advanced problems | nothing |
| MathVista | visual maths | nothing |
| FrontierMath | very hard maths | nothing |
| ARC-AGI | abstract reasoning | nothing |
| GPQA | graduate science | nothing |

## 4. Vision and multimodal

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| MMMU / MMMU-Pro | multimodal understanding | nothing |
| MathVista | visual maths | nothing |
| **DocVQA** | **document understanding** | **the nearest fit** — `docs/` reads `.docx`, `.xlsx`, `.pptx`, PDF; `scan.py` finds a scanned page |
| **ChartQA** | **chart understanding** | **partly** — a chart's *caption* is searchable (`store/media.py`); the chart itself is not read |
| TextVQA | text in images | **partly** — `ocr.py` is a seam that declines by default |
| **OCRBench** | **OCR capability** | **the seam exists, unmeasured** — no Tesseract on this machine |
| VQAv2 | visual QA | nothing |
| Video-MME | video | nothing |
| MMBench | multimodal capability | nothing |

## 5. Agents

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| GAIA | general assistant | **partly** — the orchestrator runs a goal; nothing answers an open question |
| AgentBench | agent performance | **the harness maps** — `run_pool`/`run_stages`/`run_graph` |
| WebArena | website interaction | nothing — no browser |
| BrowserGym | browser tasks | nothing |
| OSWorld | OS interaction | nothing |
| SWE-bench | autonomous development | nothing |
| **τ-bench** | **tool use in real scenarios** | **the nearest agent fit** — the tools layer plus claims/registry is the shape |
| BFCL | function calling | **partly** — tools are declared and called; nothing chooses them from prose |
| ToolBench | tool usage | **partly** — same |

## 6. Safety and reliability

| benchmark | what it tests | what vrusha can do |
|---|---|---|
| **TruthfulQA** | truthfulness | **partly** — `store/evidence.py` reports contradictions; it does not resolve them |
| **SimpleQA** | factual accuracy | **partly** — `evaluate.py` measures retrieval, not answers |
| **HaluEval** | hallucination detection | **partly** — the verifiable-summary rule (`compaction.verify`) is a hallucination check for summaries |
| **BBQ** | bias | **nothing yet** — and it is the one gap worth closing: `prose.py` extracts names, and nothing measures who it finds |
| **HarmBench** | harmful behaviour | nothing |
| **XSTest** | over-refusal | **partly** — `safety.py` has a mention rule precisely to avoid over-flagging |
| **AdvBench** | adversarial safety | **partly** — `safety.py` is an adversarial-input detector |
| CyberSecEval | cybersecurity safety | nothing |

## 7. Leaderboards

| site | what it gives | what vrusha can use |
|---|---|---|
| [Chatbot Arena](https://lmarena.ai) | human preference | nothing — no voters |
| [HF Open LLM Leaderboard](https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard) | open-model evals | **the datasets**, where downloadable |
| [Artificial Analysis](https://artificialanalysis.ai) | intelligence, speed, price | **the method** — it reports latency *and* cost together, which `evaluate.cost_of` already does |
| [Stanford HELM](https://crfm.stanford.edu/helm/) | comprehensive evaluation | **the method** — one table, many scenarios, costs included |
| [LiveBench](https://livebench.ai) | fresh questions | **the method** — refresh the questions, or the score stops meaning anything |
| [MTEB](https://huggingface.co/spaces/mteb/leaderboard) | **embedding retrieval** | **the one leaderboard that matters here** — vrusha is a retriever |

## What this table actually says

**Four of the six categories are out of reach, and not because of effort.** MMLU, HumanEval,
MATH, MMMU and most of the agent suites need a **generative model**; `vrusha` is a
retrieval and orchestration layer that runs on CPU with no model in it. Adding one would
make these runnable and would make the project something else.

**Two categories are reachable, and they are the two the project already chose:**

| category | why it fits |
|---|---|
| **retrieval** (MTEB, DocVQA, ChartQA, BEIR) | it is what the store does |
| **safety and honesty** (TruthfulQA, XSTest, AdvBench, HaluEval) | `safety.py`, `evidence.py` and `compaction.verify()` are already shaped like these |

**The gap worth naming:** **BBQ** — bias in what the extractor finds. `prose.py` decides
which names become entities, and nothing measures who it under-represents. That is a
measurable question with a dataset behind it, and it is the one benchmark in this list
that would change the code rather than the scoreboard.

## The rule, restated

**A benchmark number without its method, its machine and what it does not measure is not a
number.** Every report in `docs/benchmarks/` carries those three, and a public leaderboard
carries none of them.
