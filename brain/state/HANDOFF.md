# Handoff — 2026-12-23T15:43:21Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 13 |
| open tasks | 11 |
| done | 10 |
| failed | 1 |
| notes | 51 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 13** · done · hour-15 — p0-ledger-split: ledger rows carry config+n, validate() enforces the pair, 58 of 58 'unrecorded' stated in the doc; suite 1510/8/0 of 1518 fresh clone; 5 reader findings queued; PR 176 refused on (a)+(b); mirror repaired
- **cycle 12** · done · hour-14 — p0-composition-metric done: the four-way gap is now a committed metric on one symmetric instrument — ceiling 0.3636 n=110 [0.2798,0.4567] vs answer 0.2818 n=110 [0.2062,0.3722], selection_loss 0.2250 n=40 [0.1232,0.3750]; wave 176's 0.806 retired as an instrument artefact; PR 176 refused at the gate on (a),(b),(c); 4 notes, 4 metrics, 3 tasks, suite 1504/8/0 of 1512
- **cycle 11** · failed · hour-13 — m1-ingest-10k failed on one clause: three-unit floor met (16,324 unique chunks / 54.2 MB / 27.6M tokens n=200 CI [27.14M,28.11M]) with 67 Gutenberg books + 237 repo docs and the 8192 tokenizer trained, but the refs proof refuted ingest de-duplication (398 duplicate chunk rows) and the repo sub-floor is 12 short of a stale absolute; two follow-up tasks queued; suite 1488 passed / 6 skipped

## Next task

- `m0-export-escalate-register` — Make 4fb13ca's dead-end register and SCOPE.md visible in the store (priority 66, 0 attempt(s))

review-2026-12-23T06-48 returned blocked on 4fb13ca: docs/SCOPE.md and the dead-end register were committed with no cycle, no note and no export, so no store table mentions them; review-07-52 re-checked at 7394e8c and it still holds (`git grep -ilE 'escalat|dead.end|SCOPE' <sha> -- brain/state/` is empty). Done means a brain note that names the escalate verb, the dead-end register and docs/SCOPE.md, the approaches table carrying the dead ends the notes already hold, a cycle, an export, and a test that asserts the note and the approach rows exist. Do not re-commit the files: they are already on the branch; what is missing is the store's knowledge of them.

## Blocked — decide one of these this hour

A blocked task is a decision owed. Escalate it with a different way, fail it
with the list of what you ruled out, or say in a note why it must wait. What it
must not do is sit here for a week.

- `m0-paste-guard-into-cron` — Paste the STEP 1 guard line into the live builder cron
  - why: Blocked, not failed: docs/MASTER-PROMPT.md rev 7 carries the STEP 1 guard line and brain/guard.py is tested, but the live builder cron still has no guard, and this lane has no cron tool and may never edit a cron. A person or the master lane must paste STEP 1 of docs/MASTER-PROMPT.md rev 7 verbatim (validated against docs/LANES.md section 6 guardrail 2) and record the applied text in a plan- note. Held at the head of the queue it starves the builder; see note queue-head-not-builder-work.

_29 more task(s) in the backlog, promoted automatically as
the working set frees. They are not lost and they are not urgent._

## Still open

- `m0-paste-guard-into-cron` · blocked · Paste the STEP 1 guard line into the live builder cron
- `m3-dataset` · pending · Shards plus a seeded held-out split
- `m0-mirror-folder-by-parent` · pending · A mirror must resolve its destination folder by parent, not by name
- `m0-import-check` · pending · Make brain import verify the manifest before trusting it
- `p0-level-validation` · pending · A task's level is validated at the writer, and the six bad rows are repaired
- `m0-seed-dead-ends` · pending · Seed the approaches table with the dead ends the notes already hold
- `m0-metric-label` · pending · A metric must say which bound it quotes
- `m0-task-block-verb` · pending · Reach the blocked state from the CLI
- `m0-lane-neutral-rules` · pending · The reader prompts call themselves the builder
- `m0-metric-cycle` · pending · A metric must know which cycle it was measured in

## Newest notes

### The mirror has never run: mirror check exited 1 at the top of cycle 13, 12 cycles behind, and this hour is the repair  ·  cycle None

python -m brain mirror check at 15:36Z returned rc=1: {mirrored_cycle 0, latest_cycle 12, behind 12, mirrored_at never}. So no finished cycle has ever been marked as mirrored, and review-14-48 says the same thing from the other side: cycle 11's commit message claimed 'cycle 11 is the first mark' and no clone can observe that mark. The mirror mark is a store fact that only travels if it is exported AND marked, and it has never been either.

This hour therefore treats its own mirror (STEP 16 of the lane contract) as the repair: upload the handoff, the JSON snapshot, a new 02-cycles file and the new 06-metrics rows, then 'brain mirror mark --cycle 13' and export so the mark itself is committed. If any upload fails the mark is NOT written and the cycle is closed as failed with the error, because a done cycle that never reached the folder is a cycle the reader cannot see.

### Four reader files ingested: cycle 12 is authored t <t@t>, the mirror has never run, PR 176 fails (a) and (b)  ·  cycle None

Cycle 13 read the newest reader notes on Drive since cycle 12 (review-14-48, research-14-41, audit-14-52, fix-15-05, triage-15-19) and turned each finding into a queued task. The five that imply work:

1. audit-14-52 2a: ALL FOUR of cycle 12's commits (6385b83, 92ca916, f037d13, 599ebe3) are authored 't <t@t>' - the signature of a sandbox with no git identity. git log over the whole branch shows 4 occurrences and all 4 are in that window. docs/MASTER-PROMPT.md STEP 1 says the identity is not optional, so this is a rule that did not execute, not a missing rule. History cannot be corrected without a force-push, which is forbidden; the fix is forward-only. Queued m0-commit-identity-guard (p40): refuse the commit when git config user.email is unset or t@t, and assert the author before push.

2. audit-14-52 2b + fix-first: tests/test_harvest_search.py:104 calls _cfg('/tmp/x'), so the suite is red on any machine where /tmp/x is a file. Already queued as m0-test-tmp-path (p40) at 10:42Z and never claimed in four hours.

3. audit-14-52 #1: the two tests at tests/test_tokenizer_bpe.py:165/:178 skip unless data/tokens/tokenizer.json exists, an ignored build artifact, so the same sha measures 1510/8 on a fresh clone and 1512/6 on a builder's dirty tree. This is the cause of the split fault that has now recurred for three hours (cycle 7, cycle 11, cycle 12). Already queued as m0-suite-split-fresh-clone (p60). This hour quoted the fresh-clone split for exactly this reason.

4. audit-14-52 #4 and #5: .github/workflows/extras.yml does not install tokenizers, sentence-transformers or charset-normalizer, so three tests skip on every machine; and both workflows run on push to main only, so the branch that produces every commit is watched by nothing but a weekly cron against a lagging main. Queued m0-ci-watch-ai-dev (p40) and m0-extras-install-tokenizers (p40).

5. fix-15-05: tests/test_readme.py counts 'def test_' against a hardcoded 1399 with an absolute tolerance of 60, and the suite grows ~18 test functions an hour, so the red returns within three hours of any fix. Queued m0-readme-count-tolerance (p40): make the tolerance relative or generate the number.

PR 176 was re-examined at the gate and refused again: (a) GitHub's pytest (3.12) check is FAILURE at f2084b4 while 3.10 and extras pass, so the suite is not green on the merge result by CI's own measurement, and (b) gh pr view 176 --json reviews returns 0 - still no reviewer verdict. One line recording which conditions failed was written on the PR.

docs/schedule/current.md already equals the newest plan file (plan-2026-12-23T14-26.md, byte identical), so there was nothing to commit there this hour.

### p0-ledger-split: every row carries a config and an n, and 58 of 58 say 'unrecorded'  ·  cycle None

Cycle 13, hour-15, 15:38-16:2xZ. The task asked for the ledger split by configuration so that every row carries its config and its n. What was measured first: tools/ledger_data.py held 58 Row tuples of (wave, change, benchmark, before, after, direction, note) and NOT ONE of them recorded the configuration a number was measured in, or its sample size. The configurations are not recoverable from the data file: docs/BENCHMARK-LEDGER.md's own limits table says before/after are transcribed strings from docs/work/, so filling the column would have meant guessing 58 configurations.

WHAT CHANGED. Row now carries config: str = 'unrecorded' and n: int | None = None, positioned after note so all 58 existing rows keep their positional construction. tools/ledger_data.py::validate enforces the rule the split exists for: a row may say 'unrecorded' for both, but it may not state a sample size without a configuration (a number without its configuration is not comparable) and it may not name a configuration without a sample size (a configuration is only useful next to the n it was measured on). A blank config is refused too, because a blank is indistinguishable from a row nobody filled in, while 'unrecorded' is a fact about the ledger. tools/bench_ledger.py calls validate(ROWS) before it writes, so a new row cannot be added without answering both questions.

THE NUMBER, AND WHY IT IS 0. 58 of 58 rows say 'unrecorded' for the configuration, and 58 of 58 state no n (0.0 proportion, n=58, 95% Wilson [0.0, 0.0621]). That is not a failure of the change; it is the change's own measurement, and it is now printed in the document instead of being implied by two columns that did not exist. What remains is data entry, not code: 58 rows need their configuration read back out of docs/work/ and docs/benchmarks/ with the log open, one row at a time. Guessing a configuration to fill the column would be worse than the empty column it replaced, so it is queued as m0-ledger-config-backfill (p40) rather than attempted here.

WHAT IT COSTS. 6 new tests, ~20 lines in the data file, ~30 lines in the generator, and the doc is regenerated (python tools/bench_ledger.py; --check passes). Suite 1510 passed / 8 skipped / 0 failed of 1518 in 68.21 s on a fresh clone with no data/ directory, so the split quoted here is the fresh-clone split (rate 0.994730, 95% Wilson [0.989635, 0.997327]).

### m1-ingest-10k: three-unit floor met at 16,324 unique chunks / 54.2 MB / 27.6M tokens; the refs proof failed — a repeated book is re-chunked, not referenced  ·  cycle None

Cycle 11, hour-13, 13:36-13:55Z. Corpus built and measured; one acceptance clause refuted by measurement, and it is a defect in ingest, not in the corpus.

WHAT WAS BUILT (all measured this hour, on this clone).
1. data/tokens/tokenizer.json now exists: 'python scripts/train_tokenizer.py' -> vocab 8192, 7,933 merges, 2,724,047 train bytes over 436 files, 16 held-out files (100,785 bytes) disjoint by path hash, round_trips true, fertility 2.661, 50.6 s. This was the blocker cycle 10 named: the token unit could not be measured at all without it.
2. Books half: 67 Project Gutenberg books fetched from www.gutenberg.org/cache/epub/<id>/pg<id>.txt (HTTP 200 on all 67, 53 MB raw). Their boilerplate was stripped between the START/END OF THE PROJECT GUTENBERG EBOOK markers and only the public-domain body ingested, so the CC0-1.0 declaration covers the text actually stored and not Gutenberg's trademark header. 'python -m vrusha ingest --dir /scratch/work/corpus_books --licence CC0-1.0 --json' -> 67 documents, 67 stored, 0 rejected, 14,365 chunks, 14,365 embedded, 2m11s.
3. Repo half: 240 tracked *.md files ('git ls-files "*.md"'), ingested with --licence MIT -> 240 documents, 237 stored, 3 rejected ('secrets: 1 secret-like string(s) found'), 1,988 chunks, 5.3 s.

THE THREE UNITS (unique, de-duplicated by chunk sha, read back from data/vrusha.db).
  chunks   16,324 unique (16,751 rows before de-duplication by sha)   floor 10,000  MET
  bytes    54,171,136 characters of active chunk text                 floor 24,000,000  MET
  tokens   27,617,274, n=200 sampled chunks, 95% CI [27,141,350, 28,110,187]  floor 12,000,000  MET
Per-source split: books (CC0-1.0) 14,336 unique chunks; repo (MIT) 1,988 unique chunks; 306 stored documents.
The token number is an estimate from a random sample of 200 chunks, not a full encode: the pure-python BPE at ~1.9 bytes/token would need about 8 minutes for 54 MB. Measured bytes/token 1.9615, CI [1.9271, 1.9959]; by source 1.9065 for book prose (n=175) and 2.3466 for repo markdown (n=25), which reproduces the spec's ordering (repo prose is denser in tokens per byte) at a lower absolute ratio than the spec's 2.013/2.461 because this tokenizer was trained on this repo's own text.

THE REFS PROOF FAILED, AND THAT IS THE FINDING. The spec says: ingest one book twice and assert the second copy stores refs, not new chunks. Done exactly that, twice: 'python -m vrusha ingest --dir /scratch/work/dup --licence CC0-1.0' (the same pg1342.txt, same path) -> 1 document, 199 chunks; then the same bytes again as pg1342_copy.txt -> 1 document, 199 chunks. Both times new chunk rows, not refs. Read back: 14,763 book chunks against 14,365 before the two repeats, so 398 duplicate chunk rows were written, and 228 sha groups now hold more than one active chunk. documents.content_hash does notice the repeat (one content_hash group holds 3 documents), so the duplicate is detected at document level and then re-chunked anyway. Ingest has no refs path in practice; the claim 'the second copy stores refs' is false on this tree.

THE REPO SUB-FLOOR MISSES BY 12. Spec asks repo >= 2,000 chunks; measured 1,988 from 237 stored documents. The spec was written against 314 markdown documents at HEAD 1f3fc73; this tree has 240 tracked *.md files, so the absolute floor no longer matches the corpus it was calibrated on, and 3 further files are refused by the level-1 secrets rule. The ratio, 8.39 chunks/doc (1,988/237), is above the 6.79/doc measured at 1f3fc73. Recorded as measured, not rounded up.

WHAT WAS RULED OUT. Re-ingesting a book under a different filename does not hit a refs path (measured above). Deleting and re-ingesting is not deduplication. Lowering the repo sub-floor to 1,988 is not this hour's call; the fix is to restate the sub-floor as chunks-per-document x document count, queued as m1-repo-subfloor-ratio.

SAFE STATE. No source file changed this hour. data/ is gitignored: data/vrusha.db (the 16,324-chunk store) and data/tokens/tokenizer.json live only on this clone and are rebuilt by the three commands in this note. Store exported and pushed with this cycle; task released by fail with the measurement above.

NEXT COMMAND, in this order:
  1. python scripts/train_tokenizer.py
  2. python -m vrusha ingest --dir <books> --licence CC0-1.0 --json ; python -m vrusha ingest --dir <repo md> --licence MIT --json
  3. m1-ingest-dedup: make ingest content-address a repeated document, then re-run the pg1342 twice test and assert the second ingest reports refs with 0 new chunks.

### SciFact nDCG@10 on the full judged set: 0.4506, n=300, 95% CI [0.4050, 0.4962] — with the hash embedder, so it is not yet the comparable number  ·  cycle None

p0-scifact-full, attempt 2, done the different way the last hour's escalation asked for: fetch by known path instead of by guess. curl -sL on the mteb mirror returned HTTP 200 for all three files (corpus.jsonl 8,023,638 B, queries.jsonl 129,085 B, qrels/test.tsv 5,389 B), which the previous hour's four endpoints (ukp SSL rc=35, hf/datasets/BeIR 404, zenodo 404, allenai tree no qrels) did not.

The run: beir.load('/tmp/scifact'), 5,183 documents ingested into a fresh store (23.0 s, 4,839 active chunks), all 300 judged queries retrieved at k=10 with chunks collapsed to documents, per-query nDCG@10 from beir.score, then mean and a normal-approximation interval on the mean.

  n = 300, mean nDCG@10 = 0.450633, sample sd 0.402946, 95% CI [0.405036, 0.496229], half-width 0.0456, 6.6-7.1 s of retrieval (21.9-23.6 ms/query), 3 queries returned fewer than 10 ranked documents.

Two runs gave identical numbers to six decimals, so the instrument is deterministic on this pod.

The caveat that decides how to read it: the embedder this run got was HashEmbedder, the fallback - model2vec is not installed on this pod. bench_embedders already records model2vec as both ~31x faster and better on scifact, and the 60.35% in docs/PLAN-V7.md was almost certainly measured with it. So 0.4506 is the floor for the default install, not the number to compare against BM25's 0.665. What it does establish, and what the last hour could not: the full-set run is now possible on this pod and takes under a minute.

The subset check, same run, same config: the first 100 judged queries - which is exactly what evaluate(limit=100) takes, judged[:limit] in file order, the 100 lowest claim ids - give 0.4906, n=100, CI [0.4133, 0.5679]. So the subset was optimistic by 4.0 points here and its interval does not contain the full-set mean. Neither figure is 0.6035, which means the 60.35% is not reproducible from this tree with this embedder at either n, and no document in the repository names the embedder it was measured with. Queued as m0-eval-names-embedder (priority 55): a retrieval number must carry the embedder and the n it was measured with, in the metric row itself.

Safe state: nothing in the tree changed except this export; /tmp/scifact holds the three files. Next command, the different way and the one that makes the number comparable: pip install model2vec, re-run /scratch/work/run_scifact_full.py with VRUSHA_BEIR=/tmp/scifact, and report the pair (hash, model2vec) at n=300 so the 0.6035 can be located or retired.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| ledger_rows_with_config | 0.0 | 58 | [0.0, 0.0621] |
| suite_pass_rate | 0.99473 | 1518 | [0.989635, 0.997327] |
| ingest_corpus_unique_chunks | 16324.0 chunks | 306 |  |
| ingest_corpus_tokens | 27617274.0 tokens | 200 | [27141350.0, 28110187.0] |
| suite_pass_rate | 0.994645 ratio | 1494 | [0.989469, 0.997284] |
| scifact_ndcg10_full | 0.450633 ratio | 300 | [0.405036, 0.496229] |
| tokenizer-suite | 0.995902 tests passing | 1464 | [0.991087, 0.99812] |
| tokenizer-fertility-heldout | 2.7654 tokens per word | 16 | [2.4518, 3.0789] |
