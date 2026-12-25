# Vrusha

**Docs site:** <https://chaudharyvivek1.github.io/ai.vrusha/> — every markdown file in this repository, rendered as a website (`docs/`).

Harvest the web, file it under numeric addresses, train a small model on it.

Vrusha is a self-hosted retrieval engine. It began as a five-stage pipeline — and
those five stages are still the spine — but it now also reads office documents,
extracts a graph from prose, runs agents over a blackboard, and measures itself
against outside benchmarks.

**Every stage writes one artefact you can inspect**, and everything except the
harvest itself runs offline, so you can test the whole thing before you point it at
a website.

```
   web / files
        |
   [1] harvest  ->  what is permitted, and is it content?      manifests, raw text
        |
   [2] store    ->  what is the smallest unit worth citing?    chunks, vectors
        |
   [3] passes   ->  what is this about, what is it near?       addresses, edges
        |
   [4] tokens   ->  how is this text turned into numbers?      tokenizer, shards
        |
   [5] generate ->  what does the model learn from it?         checkpoints
```

Nothing needs a GPU, an API key or a network connection except the harvest
itself.

---

## Quickstart — 60 seconds, no network

```bash
git clone https://github.com/chaudharyvivek1/ai.vrusha
cd ai.vrusha
pip install -e .             # numpy and tokenizers; nothing else

python -m vrusha doctor                              # what this machine can do
python -m vrusha harvest --dir examples/fixtures/pages --licence MIT
python -m vrusha passes                              # assign the addresses
python -m vrusha address                             # look at the tree
python -m vrusha ask "why fuse keyword and vector search by rank"
```

The last command prints an answer with citations and the address of every
source. No model was trained and no API was called: it is retrieval plus an
extractive composer.

Then, if you want the model half:

```bash
pip install tokenizers
pip install torch --index-url https://download.pytorch.org/whl/cpu

python -m vrusha tokenize
python -m vrusha dataset
python -m vrusha train --preset tiny --steps 40
python -m vrusha generate --prompt "Retrieval"
```

Or run the whole thing, including every check, in a throwaway directory:

```bash
bash scripts/smoke_test.sh --with-train
```

---

## The address

Every unit of data gets five numbers. Reading left to right moves from the
general to the specific.

```
   2 . 1 . 3 . 4 . 17
   |   |   |   |   +-- position inside the cluster
   |   |   |   +------ cluster: what it is about
   |   |   +---------- kind: function, class, section, paragraph...
   |   +-------------- family: the language
   +------------------ domain: code, prose, data, rules, talk
```

That address is a JavaScript function in cluster 4. Everything about functions
lives under `2.2.3`; everything about JavaScript lives under `2.2`. A prefix is
a real folder, so the address tree *is* the folder tree.

Distance between two addresses uses weights that halve at each level:

```
d(a,b) = 8·|d1−d1'| + 4·|d2−d2'| + 2·|d3−d3'| + 1·|d4−d4'| + 0.5·|d5−d5'|
```

A difference in the domain costs sixteen times a difference in the position.
Two neighbours in a cluster are 0.5 apart; two things in different domains are
8.0 apart. **The left-hand number carries the big difference, the right-hand
number carries the small one.**

```bash
$ vrusha address --distance 1.1.3.1.1 1.1.3.1.2
  distance   0.50     similarity 0.667     same parent yes

$ vrusha address --distance 1.1.3.1.1 2.1.3.1.1
  distance   8.00     similarity 0.111     same parent no

$ vrusha address 2.1.3                 # browse every Python function
$ vrusha query "..." --address 2       # search code only
$ vrusha tokenize --address 2          # train the tokenizer on code only
```

Full specification, including the float form (`2.03010417`) you can sort in a
spreadsheet: [docs/ADDRESS.md](docs/ADDRESS.md).

---

## The ten levels of rules

Rules conflict, so they are numbered. Level 1 is the strictest and nothing may
override it; level 10 is preference. Lower wins, always.

| level | name | holds |
|---|---|---|
| 1 | inviolable | licence, robots.txt, secrets, personal data, safety |
| 2 | legal | attribution, copyright, terms of use |
| 3 | integrity | provenance, no fabrication, UTC timestamps |
| 4 | language | encoding, normalisation, detection confidence |
| 5 | structure | address scheme, chunk boundaries, schema |
| 6 | quality | minimum length, text ratio, link density |
| 7 | dedup | similarity thresholds, merge policy |
| 8 | retrieval | top-k, fusion weights, refusal threshold |
| 9 | training | split, token budget, sequence length |
| 10 | preference | defaults and style |

55 rules ship, in `vrusha/rules/levels/level-01` … `level-10`. The code asks the
rule set instead of hard-coding a number, and the resolver prints why:

```bash
$ vrusha rules --explain licence.allowed
  winner  level 1  licence.allowed  [allow]
  value   ["MIT", "Apache-2.0", "BSD-3-Clause", ...]
  why     Only these licences permit storing the material and training on it.
  from    levels/level-01/01-licence.json
```

Details and how to add a rule: [docs/RULES.md](docs/RULES.md).

---

## The passes

Twelve deterministic operators reshape the store. Nothing is ever deleted — a
filtered or merged chunk is deactivated and keeps its row, its text and its
address history.

| pass | level | job |
|---|---|---|
| `filter.policy` | 1 | deactivate anything the licence rules refuse |
| `filter.quality` | 6 | deactivate fragments and boilerplate |
| `filter.stale` | 3 | flag material older than the stale window |
| `merge.exact` | 7 | identical text: keep one, link the rest |
| `merge.near_duplicate` | 7 | cosine ≥ 0.97: keep one, link the rest |
| `analyse.cluster` | 5 | k-means per (domain, family, kind) |
| `analyse.centroid` | 5 | the centre of each cluster |
| `sort.stability` | 5 | order clusters by size, biggest first |
| `assign.address` | 5 | write the five-segment address |
| `reflow.address` | 5 | compact ordinals, log every change |
| `analyse.graph` | 8 | top-k nearest neighbours as edges |
| `link.parent` | 5 | every chunk points at its parent region |

```bash
vrusha passes --list
vrusha passes --only assign.address
```

The registry is the extension point: a new pass is a decorated function and one
line in the config. [docs/PASSES.md](docs/PASSES.md).

---

## Network safety

The harvester follows URLs that strangers wrote, so every one is treated as
hostile until checked.

**Authority parsing.** The hostname comes from `urlsplit().hostname`, which
strips the port, removes userinfo, drops the brackets from an IPv6 literal and
lowercases. A URL carrying `user:pass@` is refused outright: credentials let one
host be written to look like another, which is exactly how a domain restriction
is bypassed. Internationalised hostnames are normalised to IDNA so two spellings
of the same host compare equal.

**Redirects are followed by hand**, one hop at a time, and every hop is checked
before a socket opens: scheme, permitted host, resolved address, robots.txt —
in that order, because fetching robots.txt is itself a request to the host.

**Destinations are validated, not hostnames.** The name is resolved and the
*address* is checked: loopback, private, link-local, multicast, reserved and
unspecified are refused. `169.254.169.254` is the cloud metadata service, and it
is the reason this check exists. The connection is then pinned to the validated
address, so a second DNS answer cannot move it, and TLS still verifies the
certificate against the hostname.

**Bodies are bounded twice** — once on the wire, once on what they may expand
to, with the second limit enforced *during* decompression rather than after.

### Compression actually supported

| `Content-Encoding` | supported |
|---|---|
| `gzip`, `x-gzip` | yes, including **concatenated members** under one cumulative output limit |
| `deflate` | yes, both zlib-wrapped (the spec) and raw (what servers actually send) |
| `br`, `zstd` | refused with `DecompressionError`, never silently mis-decoded |
| none / `identity` | yes |

Malformed, truncated and over-limit bodies raise typed errors. A trailing-NUL
pad after the last gzip member is accepted, because the format allows it;
anything else after the last member is refused.

### Test isolation

The suite needs no network. Network tests start a `ThreadingHTTPServer` on
`127.0.0.1` inside the test process and give the fetcher `allow_hosts={"127.0.0.1"}`
— a **name allow-list**, not the `allow_private` address-class switch. Private,
link-local and metadata ranges stay blocked in every test, and the blocked-path
tests assert on a socket-level spy that the forbidden address received **zero
connection attempts**. No test contacts a public website or a cloud metadata
endpoint.

## Commands

| command | what it does |
|---|---|
| `doctor` | probe python, sqlite, FTS5, torch, rules, languages, disk |
| `search "q"` | search the web, store nothing |
| `harvest` | search/fetch/crawl, gate, chunk, embed, store |
| `ingest --dir` | the same for local files, no network |
| `passes` | run the operators that reshape the store |
| `address [region]` | browse the tree, or measure two addresses |
| `query "q"` | retrieval only — the honest view |
| `ask "q"` | retrieve, then answer with citations |
| `rules --explain KEY` | why the system decided something |
| `languages` | the profiles it carries, and detection |
| `tokenize` | train a tokenizer on the store |
| `dataset` | build binary shards |
| `train` | train the model |
| `generate` | sample from a checkpoint |
| `extract --dir` | html tables and csv into typed rows — see [docs/EXTRACT.md](docs/EXTRACT.md) |
| `tables` | the extracted tables, their schemas, and their rows |
| `joins --build` | which columns across tables are the same entity — see [docs/EXTRACT.md](docs/EXTRACT.md) |
| `math "e^{i\pi}+1=0"` | search stored formulae as formulae — see [docs/MATH.md](docs/MATH.md) |
| `research "question"` | search, fetch, extract, answer — with sources — see [docs/RESEARCH.md](docs/RESEARCH.md) |
| `tools` | dubforge, forge3d, cutforge: ready or not, and why — see [docs/TOOLS.md](docs/TOOLS.md) |
| `derive --script` | run your own transform under limits — needs `--allow-scripts` |
| `derive --table N` | a computed column from a checked formula — see [docs/EXTRACT.md](docs/EXTRACT.md) |
| `verify` | quality control over the store |
| `verify --refetch` | is what we stored still true? drift, licence, 404s |
| `index build\|stats\|drop` | the vector index — see [docs/ANN.md](docs/ANN.md) |
| `index export` | push the same chunks into RagForge (JSONL or HTTP) |
| `backends` | which engines are usable, how fast each has been — see [docs/BACKENDS.md](docs/BACKENDS.md) |
| `serve` | one JSON API, either engine behind it — see [docs/SERVE.md](docs/SERVE.md) |
| — | the plan for many agents at once: [docs/AGENTS.md](docs/AGENTS.md) |
| — | **the forward plan**: [docs/PLAN-V3.md](docs/PLAN-V3.md) |
| — | **every document, indexed**: [docs/README.md](docs/README.md) |
| `report` | one page |

Every command takes `--json`, `--root` and `--config`.

---

## Search backends

`auto` falls down the ladder and never fails because a key is missing.

| backend | needs |
|---|---|
| `tavily` | `TAVILY_API_KEY` |
| `brave` | `BRAVE_API_KEY` |
| `searxng` | `SEARXNG_URL` (your own instance) |
| `ddg` | nothing — the DuckDuckGo HTML endpoint |
| `fixtures` | nothing — a local JSON file of results |
| `store` | a database — search what you already harvested |

The fixtures backend is not a toy: it is how the pipeline is tested and demoed
offline, and how you replay a search that mattered.

---

## Status

**Working, tested.** **1399 tests** in about three minutes, no network, no GPU, no API key.

### What it does now

| layer | what works |
|---|---|
| **retrieval** | BM25 + vector + address proximity, fused by rank; **0.725 recall@5** on the project's 40 questions |
| **answers** | extractive, with citations and a real refusal path |
| **documents** | reads and writes **`.docx`, `.xlsx`, `.pptx`, PDF** — standard library only, no new dependency |
| **PDF** | text, tables, page numbers, **fillable forms with visible values** |
| **formulas** | `=SUM(B2:B9)` read as structure, **never evaluated**; `Table1[Cost]` and sheet-qualified ranges |
| **redaction** | longest-name-first, counted, and **`leaked_in_pdf=0`** |
| **OCR** | scanned pages are *found* for free (20 ms/10 pages); reading one needs Tesseract, and the command says so |
| **graph** | entities, relations (12 predicates), communities, paths, a bounded boost |
| **agents** | one loop, three shapes (pool, stages, dependency graph), remote agents over HTTP, compaction with verified summaries |
| **safety** | nine patterns for text written to be obeyed, with a mention rule so documentation is not flagged |

### What is measured

Every number has a report in [`docs/benchmarks/`](docs/benchmarks/) saying how it was
obtained and **what it does not measure**. The honest highlights:

**Every rate below carries a 95% interval**, because wave 69 showed that a bare proportion is
not a measurement — a 0.73 on fifteen questions and a 0.15 on twelve hundred look similar and are
not. `python -m bench.registry` prints the interval beside every number.

| | number | 95% interval | caveat |
|---|---|---|---|
| **answer, 1,259 questions** | **0.149** | **[0.13, 0.17]** | the most precise number here |
| **answer, 400 questions** | **0.168** | **[0.13, 0.20]** | |
| answer, **110 questions** | **0.427** | **[0.339, 0.521]** | **±0.09 wide** — the 0.733 this page used to lead with was the first fifteen items |
| retrieval, 40 questions | **0.725** | [0.57, 0.84] | model2vec; the hash fallback is 0.52 |
| retrieval, **scifact** (outside labels) | recall@10 **0.694** | [0.65, 0.74] | hash embedder — the weak one |
| the same, model2vec | nDCG@10 **0.604** | *not a proportion* | within 0.06 of published BM25 |
| against SQLite FTS5 | **0.725 vs 0.525** | [0.57,0.84] vs [0.38,0.67] | but 7.8 ms vs **1.3 ms** |
| the hybrid (either direction) | **does not pay** | *measured, not a rate* | intersection capped by the first pass; union by the ranker |
| the cross-encoder | **0.733 → 0.333** | p = 0.041 | **worse**, at 50× the latency |
| safety scanner | recall **1.00** on 20 in-domain pairs | [0.84, 1.00] | **0.25 on held-out attacks** — the honest number |
| orchestration | **3/3 companies in 921 chars** | *3 of 3* | against 2/3 in 22,970 — and 8× slower |

**The first three rows are the same measurement on three set sizes, and the ordering is the
lesson:** the number that looks best is the one you can trust least — the 0.733 that led this page for a hundred waves was **fifteen easy items**, and it converged to 0.507 on 69. The number that
looks worst (0.149) is the one with a ±0.02 interval.

### What is not built

- **The model is not trained on a real corpus.** `tiny` on 20k tokens produces fluent
  repetition; that is the honest result of 20k tokens, not a bug.
  [docs/MODEL.md](docs/MODEL.md) has the arithmetic.
- **No generative answers.** `ask` is extractive — it quotes and cites, it does not write.
- **Three seams decline by default**: a headless browser, Tesseract, and a cross-encoder.
  Each is built, each says what to install, and **none is measured on this machine**.
- **The graph is a business-relation extractor.** On arXiv abstracts it finds 8 edges where
  company articles give 332; the predicate set is a business vocabulary.
- **No vector index beyond SQLite** — exact scan, sqlite-vec, or centroids. Fine at 10⁵
  chunks, untested at 10⁷.

---

## Requirements

Python 3.10+ and `numpy`. Everything else is an upgrade:

| package | why | if missing |
|---|---|---|
| `tokenizers` | fast byte-level BPE | a pure-python trainer is used: correct, slow above ~1M chars |
| `torch` | train and generate | harvest, store, passes, query, tokenize and dataset still work |
| `sentence-transformers` | in-process embeddings | the hash backend is used |

```bash
pip install vrusha                # from PyPI: the package and its CLI
pip install "vrusha[all]"         # plus tokenizers, torch, sentence-transformers

pip install -e .                  # or, from a clone
```

---

## Layout

```
vrusha/
  cli.py          every command; the only entry point
  config.py       every tunable, with the defaults the tests use
  ingest.py       documents -> chunks -> vectors -> database
  answer.py       retrieve, then answer with a model or the composer
  report.py       the one-pager
  verify.py       quality control over the store
  doctor.py       what this machine can do
  harvest/        search, fetch, gates
  store/          address, chunk, embed, db, passes, query
  rules/          the resolver and levels/level-01 .. level-10
  languages/      the registry and 20 profiles
  tokens/         bpe, dataset
  generate/       model, train, compose, sample
  docs/           docx, xlsx, pptx, pdf, formula, redact, scan, read
  eval_sets/      beir, baseline, safety, heldout, planted, names
  orchestrator.py one loop, three shapes; remote.py, compaction, evidence
docs/             26 design documents, 78 work logs, 50 benchmark reports
bench/            48 benchmarks, all registered, all runnable
examples/         fixtures: a local "web", 2 corpora (38 company articles, 24 abstracts)
scripts/          gen_rules.py, gen_languages.py, smoke_test.sh
tools/            docs_index.py — the documentation index, generated
tests/            1048 tests, including one per audit finding
```

---

## Docs

| document | what it answers |
|---|---|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | what each stage owns, and what is deliberately not here |
| [ADDRESS.md](docs/ADDRESS.md) | the address scheme in full |
| [RULES.md](docs/RULES.md) | the ten levels and how to add a rule |
| [PASSES.md](docs/PASSES.md) | each pass, why the order matters, how to add one |
| [OPERATIONS.md](docs/OPERATIONS.md) | the daily loop, what you may harvest, troubleshooting |
| [MODEL.md](docs/MODEL.md) | presets, token budget, measured throughput, limits |
| [QUICKSTART.md](QUICKSTART.md) | **install, ingest, where the database is** — every command verified |
| [README.md](docs/README.md) | **the index**: every document in the repository, generated |
| [PLAN-V3.md](docs/PLAN-V3.md) · [PLAN-V4.md](docs/PLAN-V4.md) | the two plans, 40 and 8 parts, and what each had to prove |
| [benchmarks/](docs/benchmarks/) | 50 reports: every number, its method, and what it does not measure |
| [REVIEW-SCHEDULE.md](docs/REVIEW-SCHEDULE.md) | the file-by-file review, and the gaps it found |
| [ANSWER-SELECTION.md](docs/ANSWER-SELECTION.md) | **which sentence gets quoted, and the three conditions a signal must meet** |
| [BENCHMARK-LEDGER.md](docs/BENCHMARK-LEDGER.md) | **every change, and whether the benchmark went up, down, or nowhere** |
| [DRIVE-SYNC.md](docs/DRIVE-SYNC.md) | the exported data folder, and how to refresh it |

**The one line worth knowing:** a design document without a work log is a plan nobody ran;
a work log without a benchmark is a claim nobody measured.

## Licence

MIT. The code is yours. What you harvest is not covered by that, and the gates
are there to remind you.
