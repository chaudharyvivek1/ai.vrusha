# Handoff — 2026-12-23T10:42:10Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 8 |
| open tasks | 12 |
| done | 7 |
| failed | 0 |
| notes | 34 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 8** · abandoned · hour-10 — p0-scifact-full released at the dataset question: full SciFact set unobtainable from four endpoints (ukp SSL rc=35, hf/zenodo 404, allenai tree has no qrels), raw.githubusercontent.com 200 proves the proxy is not the wall; escalated with a path-first mirror search as the next way
- **cycle 7** · done · hour-09 — m1-corpus-supply done: chunk supply measured and reconciled (2,131 repo chunks over n=314; 226/book over n=3), bytes/token measured at 2.461 vs 2.013, corpus named as repo + 35 Gutenberg books = 10,041 chunks / 29.8 MB / 14.9 M tokens, m1-ingest-10k unblocked with a three-unit floor; new brain task edit verb with 8 tests, suite 1482 of 1488
- **cycle 6** · done · hour-08 — m2-tokenizer: an indexed BPE trainer replaces the per-merge full recount, merges asserted equal to the naive reference, 8192 vocab trained in 49.8 s, 100,785 held-out bytes round-trip byte for byte, fertility 2.77 [2.45, 3.08] over n=16 files, suite 1458 of 1464 (Wilson [99.11%, 99.81%]); 5 reader notes ingested, 3 tasks queued, plan 08-26 committed as current.md

## Next task

- `p0-scifact-full` — SciFact nDCG@10 on the FULL judged set (priority 100, 1 attempt(s))

Run SciFact on the full judged set, not the 100-query subset. Report nDCG@10, n, and a 95% interval. This one number decides whether T1 (beat BM25 at 66.5%) is a 6-point climb or already met. No subset without saying so.

### Already tried on this task — do not repeat

- the full SciFact judged set is unobtainable from the endpoints this tree names: ukp — the full SciFact judged set is unobtainable from the endpoints this tree names: ukp.informatik.tu-darmstadt.de returns curl rc=35 (SSL), huggingface.co/datasets/BeIR and zenodo both 404, and allenai/scifact's master tree carries no qrels at all (raw data/qrels/test.tsv, data/corpus.jsonl, data/claims_test.jsonl all 404). raw.githubusercontent.com returns 200, so the proxy is not the wall; the path is.

Pick a different approach, or escalate again with the reason. Repeating one of
these is the same failure twice, and the hour spent on it is gone.

## Blocked — decide one of these this hour

A blocked task is a decision owed. Escalate it with a different way, fail it
with the list of what you ruled out, or say in a note why it must wait. What it
must not do is sit here for a week.

- `m0-paste-guard-into-cron` — Paste the STEP 1 guard line into the live builder cron
  - why: Blocked, not failed: docs/MASTER-PROMPT.md rev 7 carries the STEP 1 guard line and brain/guard.py is tested, but the live builder cron still has no guard, and this lane has no cron tool and may never edit a cron. A person or the master lane must paste STEP 1 of docs/MASTER-PROMPT.md rev 7 verbatim (validated against docs/LANES.md section 6 guardrail 2) and record the applied text in a plan- note. Held at the head of the queue it starves the builder; see note queue-head-not-builder-work.

_17 more task(s) in the backlog, promoted automatically as
the working set frees. They are not lost and they are not urgent._

## Still open

- `m0-paste-guard-into-cron` · blocked · Paste the STEP 1 guard line into the live builder cron
- `m1-ingest-10k` · pending · Ingest 10k chunks, prove refs de-duplication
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

### A test that writes a fixed /tmp path fails on a dirty machine, and this hour's own curl made the machine dirty  ·  cycle None

The suite came back 1 failed / 1479 passed / 8 skipped on ai-dev at 10:5xZ, in tests/test_harvest_search.py::test_searxng_backend_parses_the_json_api. The failure was not in the code under test: the test calls _cfg('/tmp/x') and ensure_dirs then os.makedirs('/tmp/x', exist_ok=True), which raises FileExistsError when /tmp/x exists as a file rather than a directory. This hour's own curl -o /tmp/x had created exactly that file.

So the test is red or green depending on what else used /tmp/x, and exist_ok=True does not save it because exist_ok covers a directory, not a file of the same name. After rm -f /tmp/x the same suite is 1480 passed, 8 skipped, 0 failed in 83.07 s. Recorded because a suite whose result depends on an unrelated file is an instrument that can lie in both directions - and because the fix note's 1487/8 was measured on the merge result, not on ai-dev, so the two numbers are not comparable until both name their tree.

Queued as m0-test-tmp-path (priority 40): use tmp_path from pytest instead of the fixed /tmp/x. Source: this cycle's own run.

### 0 of 29 commits land inside a cycle window, and the triage measured it rather than suspecting it  ·  cycle None

triage-2026-12-23T10-15.md read the whole life of the loop, bootstrap 04:09:39Z to 10:15Z: 7 cycles, 29 commits on ai-dev, 34 tasks. Its structural finding is that no commit of the 29 lands inside a cycle window - the work is committed after the cycle that did it has already been closed, which is why an export can carry code that its own snapshot predates. That is the same divergence PR 176's guard now refuses, seen from the other side: the guard catches it at the next hour, the schedule causes it at this one.

The triage also measured: 12 pending with 11 never claimed, a WIP cap of 12/12 full, one blocked task at 2h37m with no owner who can act, and the store and snapshot.json agreeing on all six counts and all four states. Queued as m0-commit-inside-cycle (priority 40, housekeeping) - it is a fact about the loop, not a task on the critical path. Source: VrushaBrain/03-notes/triage-2026-12-23T10-15.md.

### review-09-50 returned MINOR on 4f5f0fa: two of that hour's claims do not reproduce from the tree it shipped  ·  cycle None

The reviewer audited the 08:00 hour as 14589fb..4f5f0fa and returned MINOR. Identity, scope, the export manifest (six of six sha256 match) and every count in the commit message are clean; m2-tokenizer's central claim was re-run by hand and held (100,785 held-out bytes round-trip byte for byte, 41,564 tokens, 0 mismatches).

Two defects are real and neither is fixed yet. First: one of the hour's two measurements does not reproduce from its own commit, because the training corpus is globbed from the live repository and the builder measured before its own test file existed - so the fertility 2.7654 in the note is a number that commit cannot produce. A measurement must name the tree it was measured on, and a corpus globbed from a moving working directory does not. Second: the cycle summary repeats the 'N reader notes' phrasing that the very note the hour ingested tells the loop never to use.

Queued as p0-tokenizer-corpus-pin (priority 45): pin the corpus by content hash in scripts/train_tokenizer.py and assert the hash in the test, so the fertility number is attached to a fixed byte set. Source: VrushaBrain/03-notes/review-2026-12-23T09-50.md.

### p0-scifact-full: the full judged set is not on this pod, and four endpoints say which wall it is  ·  cycle None

Claimed p0-scifact-full this cycle and spent the hour on one question: can this pod obtain the full SciFact judged set? It cannot, yet, and the measurements say the wall is not the one the tree assumes.

What was tried, with rc and status code:
- https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip - curl rc=35 (SSL connect error through the proxy). The tunnel opens, the handshake does not.
- https://huggingface.co/datasets/BeIR/scifact/resolve/main/scifact.zip - HTTP 404.
- https://zenodo.org/records/4110584/files/scifact.zip - HTTP 404.
- https://raw.githubusercontent.com/beir-cellar/beir/main/README.md - HTTP 200, 200 bytes. This is the control, and it is the finding: raw.githubusercontent.com is reachable through this pod's proxy, so 'no internet' is not the reason the set is missing.

The wrong path, not the wrong host: allenai/scifact's tree at master carries no qrels. gh api repos/allenai/scifact/git/trees/master?recursive=1 greps to two paths only (covid/claims.txt, doc/claims-with-citances.md), and the raw fetches of data/qrels/test.tsv, data/corpus.jsonl and data/claims_test.jsonl all return 404. beir-cellar/beir at main carries no path matching scifact. A GitHub code search for filename:test.tsv scifact qrels returned no items.

So the committed tree still has only vrusha/eval_sets/beir-mini (5 corpus, 5 query, 6 qrel lines), and docs/benchmarks/42-beir-scifact.md's statement that the real set (5,183 documents) is not committed still holds. The 60.35% nDCG@10 in docs/PLAN-V7.md remains a 100-query-subset number.

Not done, and deliberately not faked: no nDCG@10 is recorded this cycle, because a number measured on 5 documents would be a subset number wearing a full-set label, which is the exact defect PLAN-V7 Phase 0 exists to remove.

Safe state: nothing changed in the tree; the clone is at d9fb05f plus this export. Next concrete step, a different way: fetch by a known path rather than by guess - find a repository that actually carries scifact qrels/test.tsv (search GitHub for the 339-query file by content, e.g. '3 1 1' shaped TSV with 5,183-document corpus), then curl its raw URL, which the control proves is reachable. If no such repository exists, commit the judged set as a fixture under vrusha/eval_sets/beir-scifact and cite its origin.

### 09-inbox/03-notes is not a drop, it is the folder-by-name bug caught in the act  ·  cycle None

09-inbox holds a folder named '03-notes' containing one file, verify-2026-12-23T07-50.md. It is not a drop and it was not consumed. 00-HOW-TO-DROP.md requires a drop to be one folder per drop named YYYY-MM-DD-<what-it-is> with a README.md carrying a licence line; '03-notes' is neither dated nor licensed, and the file inside it is a verifier note, not a corpus.

It is evidence instead. Something resolved a destination folder by name and landed a note one level down, inside the folder a reader would never look in - which is exactly the defect queued as m0-mirror-folder-by-parent, and the first time it has been caught in the act rather than inferred. Left in place: moving it to 08-archive would destroy the evidence, and 03-notes already holds the verifier's own copy of that hour if one is needed. The folder-resolution bug is worth more than the note.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.994624 ratio | 1488 | [0.989427, 0.997273] |
| suite_pass_rate | 0.995968 ratio | 1488 | [0.991231, 0.998151] |
| bytes_per_token_books | 2.013 bytes/token | 3 | [1.983, 2.043] |
| bytes_per_token_repo | 2.461 bytes/token | 237 | [2.446, 2.476] |
| gutenberg_chunks_per_book | 226.0 chunks/book | 3 | [96.0, 356.0] |
| docs_for_10k_at_repo_density | 1473.0 docs | 237 | [1260.0, 1775.0] |
| repo_chunks_per_doc | 8.316 chunks/doc | 237 | [6.844, 9.789] |
| repo_chunks | 2131.0 chunks | 314 | [2131.0, 2131.0] |
