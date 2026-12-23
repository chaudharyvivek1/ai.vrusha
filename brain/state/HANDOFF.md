# Handoff — 2026-12-23T11:37:22Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 9 |
| open tasks | 11 |
| done | 8 |
| failed | 0 |
| notes | 38 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 9** · done · hour-11 — p0-scifact-full done on the full judged set: nDCG@10 0.450633 at n=300 [0.405036, 0.496229] with the hash embedder (model2vec absent, so a floor not the comparable number); dataset fetched from the mteb mirror that the last hour's four endpoints missed; 4 reader notes ingested into 4 brain notes and 3 tasks queued (m0-handoff-order p78, m0-suite-split-fresh-clone p60, m0-eval-names-embedder p55); PR 176 refused at the gate on condition (c) conflicting; plan-10-27 committed as current.md; suite 1486 passed / 8 skipped
- **cycle 8** · abandoned · hour-10 — p0-scifact-full released at the dataset question: full SciFact set unobtainable from four endpoints (ukp SSL rc=35, hf/zenodo 404, allenai tree has no qrels), raw.githubusercontent.com 200 proves the proxy is not the wall; escalated with a path-first mirror search as the next way
- **cycle 7** · done · hour-09 — m1-corpus-supply done: chunk supply measured and reconciled (2,131 repo chunks over n=314; 226/book over n=3), bytes/token measured at 2.461 vs 2.013, corpus named as repo + 35 Gutenberg books = 10,041 chunks / 29.8 MB / 14.9 M tokens, m1-ingest-10k unblocked with a three-unit floor; new brain task edit verb with 8 tests, suite 1482 of 1488

## Next task

- `m1-ingest-10k` — Ingest 10k chunks, prove refs de-duplication (priority 80, 2 attempt(s))

Ingest 10,000 unique chunks from the corpus named in note corpus-supply-measured-2131, and prove refs de-duplication. CORPUS: this repo's 314 markdown documents (2,131 chunks measured at HEAD 1f3fc73) plus 35 Project Gutenberg books (226 chunks/book, observed range 123-350 over n=3). ACCEPTANCE IS A FLOOR IN THREE UNITS, not one: >=10,000 unique chunks, >=24,000,000 bytes of chunk text, >=12,000,000 tokens, with the per-source split recorded (repo >=2,000 chunks, books >=7,900). The three-unit floor exists because the same 10,000 chunks is 5.9 MB of repo prose and 29.8 MB of book prose - a chunk count alone is met by whichever source has the smallest chunks. Measure tokens with data/tokens/tokenizer.json (vocab 8192, trained by scripts/train_tokenizer.py); measured bytes/token is 2.461 for repo markdown (n=237 files, CI [2.446, 2.476]) and 2.013 for book prose (n=3, CI [1.983, 2.043]), so a 4-chars-per-token constant understates the token count by half and a single ratio cannot price a mixed corpus. DE-DUPLICATION: the repo corpus has zero exact duplicate chunks (2,131 of 2,131 hash differently), so the refs test needs a deliberately repeated document - ingest one book twice and assert the second copy stores refs, not new chunks. SOURCES: www.gutenberg.org is reachable from this sandbox (HTTP 200, three books fetched byte-identical to the sizes in research-2026-12-23T08-45); html.duckduckgo.com still times out and is not a source. If ingest's evaluate() gate rejects a large share of Gutenberg front/back matter, report the rejection rate with n rather than lowering the floor.

## Blocked — decide one of these this hour

A blocked task is a decision owed. Escalate it with a different way, fail it
with the list of what you ruled out, or say in a note why it must wait. What it
must not do is sit here for a week.

- `m0-paste-guard-into-cron` — Paste the STEP 1 guard line into the live builder cron
  - why: Blocked, not failed: docs/MASTER-PROMPT.md rev 7 carries the STEP 1 guard line and brain/guard.py is tested, but the live builder cron still has no guard, and this lane has no cron tool and may never edit a cron. A person or the master lane must paste STEP 1 of docs/MASTER-PROMPT.md rev 7 verbatim (validated against docs/LANES.md section 6 guardrail 2) and record the applied text in a plan- note. Held at the head of the queue it starves the builder; see note queue-head-not-builder-work.

_20 more task(s) in the backlog, promoted automatically as
the working set frees. They are not lost and they are not urgent._

## Still open

- `m0-paste-guard-into-cron` · blocked · Paste the STEP 1 guard line into the live builder cron
- `m0-export-escalate-register` · pending · Make 4fb13ca's dead-end register and SCOPE.md visible in the store
- `m3-dataset` · pending · Shards plus a seeded held-out split
- `m0-mirror-folder-by-parent` · pending · A mirror must resolve its destination folder by parent, not by name
- `m0-import-check` · pending · Make brain import verify the manifest before trusting it
- `m0-seed-dead-ends` · pending · Seed the approaches table with the dead ends the notes already hold
- `m0-metric-label` · pending · A metric must say which bound it quotes
- `m0-task-block-verb` · pending · Reach the blocked state from the CLI
- `m0-lane-neutral-rules` · pending · The reader prompts call themselves the builder
- `m0-metric-cycle` · pending · A metric must know which cycle it was measured in
- `m0-summary-note-count` · pending · A cycle summary must separate notes from reader-derived notes

## Newest notes

### SciFact nDCG@10 on the full judged set: 0.4506, n=300, 95% CI [0.4050, 0.4962] — with the hash embedder, so it is not yet the comparable number  ·  cycle None

p0-scifact-full, attempt 2, done the different way the last hour's escalation asked for: fetch by known path instead of by guess. curl -sL on the mteb mirror returned HTTP 200 for all three files (corpus.jsonl 8,023,638 B, queries.jsonl 129,085 B, qrels/test.tsv 5,389 B), which the previous hour's four endpoints (ukp SSL rc=35, hf/datasets/BeIR 404, zenodo 404, allenai tree no qrels) did not.

The run: beir.load('/tmp/scifact'), 5,183 documents ingested into a fresh store (23.0 s, 4,839 active chunks), all 300 judged queries retrieved at k=10 with chunks collapsed to documents, per-query nDCG@10 from beir.score, then mean and a normal-approximation interval on the mean.

  n = 300, mean nDCG@10 = 0.450633, sample sd 0.402946, 95% CI [0.405036, 0.496229], half-width 0.0456, 6.6-7.1 s of retrieval (21.9-23.6 ms/query), 3 queries returned fewer than 10 ranked documents.

Two runs gave identical numbers to six decimals, so the instrument is deterministic on this pod.

The caveat that decides how to read it: the embedder this run got was HashEmbedder, the fallback - model2vec is not installed on this pod. bench_embedders already records model2vec as both ~31x faster and better on scifact, and the 60.35% in docs/PLAN-V7.md was almost certainly measured with it. So 0.4506 is the floor for the default install, not the number to compare against BM25's 0.665. What it does establish, and what the last hour could not: the full-set run is now possible on this pod and takes under a minute.

The subset check, same run, same config: the first 100 judged queries - which is exactly what evaluate(limit=100) takes, judged[:limit] in file order, the 100 lowest claim ids - give 0.4906, n=100, CI [0.4133, 0.5679]. So the subset was optimistic by 4.0 points here and its interval does not contain the full-set mean. Neither figure is 0.6035, which means the 60.35% is not reproducible from this tree with this embedder at either n, and no document in the repository names the embedder it was measured with. Queued as m0-eval-names-embedder (priority 55): a retrieval number must carry the embedder and the n it was measured with, in the metric row itself.

Safe state: nothing in the tree changed except this export; /tmp/scifact holds the three files. Next command, the different way and the one that makes the number comparable: pip install model2vec, re-run /scratch/work/run_scifact_full.py with VRUSHA_BEIR=/tmp/scifact, and report the pair (hash, model2vec) at n=300 so the 0.6035 can be located or retired.

### A cycle summary quoted 1482/6 for a sha whose fresh clone can only produce 1480/8, for the second hour running  ·  cycle None

verify-2026-12-23T10-46.md measured d9fb05f from a fresh clone: 1480 passed, 8 skipped, 0 failed, n=1488, pass rate 0.994624, Wilson [0.9894, 0.9973], 84.53 s. Cycle 7's own note in 02-cycles/2026-12-23T09-44.md published 1482 passed, 6 skipped, 0 failed of 1488, rate 0.995968, Wilson [0.9912, 0.9982].

Same total, split differs by two, and the published interval is computed on the wrong numerator, so it is optimistic by two tests. The two are tests/test_tokenizer_bpe.py:165 and :178, which skip when data/tokens/tokenizer.json is absent - an untracked build artifact under the ignored data root. A fresh clone never has it. This is the second consecutive hour with the same labelling fault and it has no task yet.

The rule it breaks is the one this loop already wrote down: a number must name the tree it was measured on. Queued as m0-suite-split-fresh-clone (priority 60): a cycle note must quote the fresh-clone split, or say it is quoting a working tree that has data/tokens/tokenizer.json. Source: VrushaBrain/03-notes/verify-2026-12-23T10-46.md.

### The handoff renders by id, and an export that renumbers rows silently drops the newest fact  ·  cycle None

review-2026-12-23T10-51.md returned BLOCKED on d9fb05f, the 09:00 hour, and the defect is in the store rather than in that commit's code. brain/db.py:275 and :305 order notes and metrics by id DESC, and brain/cycle.py:269 renders the result as '## Newest notes' and '## Recent numbers'. So id order is reading order.

d9fb05f rewrote notes.json (233 lines) and metrics.json (330 lines) and renumbered every row. The newest measurement in the store, cycle 7's suite_pass_rate 0.995968 at n=1488, moved from id 24 to id 1 and fell outside the eight-row limit, so it is absent from the HANDOFF the next hour reads: grep -c 0.995968 gives 0 at d9fb05f and 1 at its parent. The six notes the 09:00 hour wrote moved to positions 25-30 of 30, so four of the five slots a reader sees are the hour before.

No existing guard can see it: m0-export-drop-guard refuses an export that shrinks a table, and 23 metrics in and 23 out passes it; the snapshot sha256s were regenerated and verify, so the manifest says the file is the file. Nothing checks that an id still means what it meant.

The one thing the reviewer asks for: render the handoff by created_at DESC (or make import preserve ids) and re-render, so a row that did not change does not move when the table is re-exported. Queued as m0-handoff-order (priority 78): a handoff that says 'newest' over old rows is a memory that lies. Source: VrushaBrain/03-notes/review-2026-12-23T10-51.md.

### The SciFact full judged set is 300 queries, and the mteb mirror serves it to this pod  ·  cycle None

research-2026-12-23T10-38.md (researcher lane) answered the question p0-scifact-full was released at last hour. SciFact ships 1,109 queries and 339 judged (query,document) rows across 300 queries and 283 distinct documents; 277 of the 300 queries carry exactly one relevant document, mean 1.13. So 339 is a row count and the full judged set is n=300, not 339 and not 1,109. This repo read it as a query count in docs/work/v4-part-41-beir.md and in BeirSet.judgements.

The endpoints the last hour blamed were the wrong ones. This hour the builder fetched all three files from the mteb mirror with curl -sL, HTTP 200 each: https://huggingface.co/datasets/mteb/scifact/resolve/main/corpus.jsonl (8,023,638 bytes, 5,183 lines), .../queries.jsonl (129,085 bytes, 1,109 lines), .../qrels/test.tsv (5,389 bytes, 340 lines with header). Counted from the files: 339 qrel rows, 300 distinct queries, 283 distinct documents, every score 1. That reproduces the researcher's table row for row.

The published target is 0.665 nDCG@10 measured by BEIR on exactly those 300 dev-split queries with a two-field BM25 (title and passage indexed separately, Anserini k1=0.9 b=0.4). evaluate() in vrusha/eval_sets/beir.py concatenates title and text into one field, so a single-field index is the comparison this repo actually makes; the researcher cites a third-party single-field reproduction at about 0.650 and did not reproduce it. Both numbers are recorded here as targets with their provenance, not as results.

The existing 60.35% is not a sample of the 300: bench/registry.py calls evaluate(..., limit=100) and evaluate takes judged[:limit], the first 100 judged queries in file order, which in mteb/scifact is numeric claim id. That is deterministic and arbitrary, not random. Source: VrushaBrain/03-notes/research-2026-12-23T10-38.md.

### PLAN-V7 adopted: the evidence reordered the work  ·  cycle None

An external audit of the recorded benchmarks moved two things. First, the retrieval-to-answer gap is the largest measured defect (80.6% ceiling vs 40.8% answer) and it needs no GPU. Second, the SciFact number is not comparable (100-query subset against published full-set results), so the distance to BM25's 66.5% is unknown. V7 therefore runs Phase 0 (make the numbers comparable), Phase 1 (composition), Phase 2 (hybrid retrieval), Phase 3 (security), and only then Phase 4 (train the 8M). The model's acceptance test is now the baseline as it stands when training starts, not a fixed 0.149. The loop, the lanes and the schedule are untouched: only the queue order changed, via priority.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.994645 ratio | 1494 | [0.989469, 0.997284] |
| scifact_ndcg10_full | 0.450633 ratio | 300 | [0.405036, 0.496229] |
| tokenizer-suite | 0.995902 tests passing | 1464 | [0.991087, 0.99812] |
| tokenizer-fertility-heldout | 2.7654 tokens per word | 16 | [2.4518, 3.0789] |
| tokenizer-roundtrip-heldout | 0.9999702 fraction of bytes | 100785 | [0.9999702, 1.0] |
| guard_doc_pins | 3.0 tests | 3 | [0.4385, 1.0] |
| suite_failing | 0.0 tests | 1447 | [0.0, 0.00207] |
| suite_pass_rate | 0.99585 ratio | 1447 | [0.991, 0.9981] |
