# Handoff — 2026-12-23T12:43:34Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 10 |
| open tasks | 12 |
| done | 8 |
| failed | 0 |
| notes | 42 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 10** · abandoned · hour-12 — m1-ingest-10k carried over at the books half: repo-half probe measured 7.65 chunks/doc over n=235 [7.09,8.20] in 3.4 s, token floor unmeasurable without data/tokens/tokenizer.json; PR 176 refused at the gate on (b) no reviewer verdict; plan-12-27 committed as current.md; suite 1486 passed / 8 skipped
- **cycle 9** · done · hour-11 — p0-scifact-full done on the full judged set: nDCG@10 0.450633 at n=300 [0.405036, 0.496229] with the hash embedder (model2vec absent, so a floor not the comparable number); dataset fetched from the mteb mirror that the last hour's four endpoints missed; 4 reader notes ingested into 4 brain notes and 3 tasks queued (m0-handoff-order p78, m0-suite-split-fresh-clone p60, m0-eval-names-embedder p55); PR 176 refused at the gate on condition (c) conflicting; plan-10-27 committed as current.md; suite 1486 passed / 8 skipped
- **cycle 8** · abandoned · hour-10 — p0-scifact-full released at the dataset question: full SciFact set unobtainable from four endpoints (ukp SSL rc=35, hf/zenodo 404, allenai tree has no qrels), raw.githubusercontent.com 200 proves the proxy is not the wall; escalated with a path-first mirror search as the next way

## Next task

- `m1-ingest-10k` — Ingest 10k chunks, prove refs de-duplication (priority 80, 3 attempt(s))

Ingest 10,000 unique chunks from the corpus named in note corpus-supply-measured-2131, and prove refs de-duplication. CORPUS: this repo's 314 markdown documents (2,131 chunks measured at HEAD 1f3fc73) plus 35 Project Gutenberg books (226 chunks/book, observed range 123-350 over n=3). ACCEPTANCE IS A FLOOR IN THREE UNITS, not one: >=10,000 unique chunks, >=24,000,000 bytes of chunk text, >=12,000,000 tokens, with the per-source split recorded (repo >=2,000 chunks, books >=7,900). The three-unit floor exists because the same 10,000 chunks is 5.9 MB of repo prose and 29.8 MB of book prose - a chunk count alone is met by whichever source has the smallest chunks. Measure tokens with data/tokens/tokenizer.json (vocab 8192, trained by scripts/train_tokenizer.py); measured bytes/token is 2.461 for repo markdown (n=237 files, CI [2.446, 2.476]) and 2.013 for book prose (n=3, CI [1.983, 2.043]), so a 4-chars-per-token constant understates the token count by half and a single ratio cannot price a mixed corpus. DE-DUPLICATION: the repo corpus has zero exact duplicate chunks (2,131 of 2,131 hash differently), so the refs test needs a deliberately repeated document - ingest one book twice and assert the second copy stores refs, not new chunks. SOURCES: www.gutenberg.org is reachable from this sandbox (HTTP 200, three books fetched byte-identical to the sizes in research-2026-12-23T08-45); html.duckduckgo.com still times out and is not a source. If ingest's evaluate() gate rejects a large share of Gutenberg front/back matter, report the rejection rate with n rather than lowering the floor.

## Blocked — decide one of these this hour

A blocked task is a decision owed. Escalate it with a different way, fail it
with the list of what you ruled out, or say in a note why it must wait. What it
must not do is sit here for a week.

- `m0-paste-guard-into-cron` — Paste the STEP 1 guard line into the live builder cron
  - why: Blocked, not failed: docs/MASTER-PROMPT.md rev 7 carries the STEP 1 guard line and brain/guard.py is tested, but the live builder cron still has no guard, and this lane has no cron tool and may never edit a cron. A person or the master lane must paste STEP 1 of docs/MASTER-PROMPT.md rev 7 verbatim (validated against docs/LANES.md section 6 guardrail 2) and record the applied text in a plan- note. Held at the head of the queue it starves the builder; see note queue-head-not-builder-work.

_21 more task(s) in the backlog, promoted automatically as
the working set frees. They are not lost and they are not urgent._

## Still open

- `m0-paste-guard-into-cron` · blocked · Paste the STEP 1 guard line into the live builder cron
- `m0-export-escalate-register` · pending · Make 4fb13ca's dead-end register and SCOPE.md visible in the store
- `m3-dataset` · pending · Shards plus a seeded held-out split
- `m0-mirror-folder-by-parent` · pending · A mirror must resolve its destination folder by parent, not by name
- `m0-import-check` · pending · Make brain import verify the manifest before trusting it
- `p0-level-validation` · pending · A task's level is validated at the writer, and the six bad rows are repaired
- `m0-seed-dead-ends` · pending · Seed the approaches table with the dead ends the notes already hold
- `m0-metric-label` · pending · A metric must say which bound it quotes
- `m0-task-block-verb` · pending · Reach the blocked state from the CLI
- `m0-lane-neutral-rules` · pending · The reader prompts call themselves the builder
- `m0-metric-cycle` · pending · A metric must know which cycle it was measured in
- `m0-summary-note-count` · pending · A cycle summary must separate notes from reader-derived notes

## Newest notes

### m1-ingest-10k carried over at the books half: the repo half measures 7.65 chunks a document in 3.4 s, the token unit needs a tokenizer that is not in the tree  ·  cycle None

Cycle 10, claimed 12:41Z, released 12:47Z. Where I stopped, what is safe, what to run next.

MEASURED THIS HOUR (a probe, not the floor). 'python -m vrusha ingest --dir docs --licence MIT --json' on this clone, 3.4 s wall clock:
  documents 238, stored 235, rejected 3 (all three: 'secrets: 1 secret-like string(s) found'), chunks 1797, embedded 1797.
Per-document distribution read back from data/vrusha.db (chunks where active=1, grouped by doc_id): n = 235 documents, mean 7.6468 chunks/doc, sd 4.331, 95% CI [7.0931, 8.2005] (normal approximation, se = sd/sqrt(n)), total 1,797 chunks and 960,944 characters of chunk text.

WHY THAT MATTERS TO THE FLOOR. The spec's repo floor is >=2,000 chunks from 314 markdown documents, and the earlier measurement was 2,131 chunks at HEAD 1f3fc73 (6.79/doc). This probe on docs/ alone, 238 files at 7.65/doc, is consistent with that and slightly above it, so the repo half clears its 2,000 floor and the full-repo run should land near 2,400. The byte floor (24,000,000) cannot come from the repo: 235 docs produced 960,944 characters, so the repo half is roughly 1.3 MB of chunk text. The books half carries ~22.7 MB of the 24 MB and ~12M of the 12M tokens, exactly as the spec's own arithmetic says.

WHY I DID NOT FINISH. Two things are not in the tree and both are on the critical path: data/tokens/tokenizer.json does not exist in this clone (data/ is gitignored), so the token unit of the floor cannot be measured at all until scripts/train_tokenizer.py has been run to train a vocab-8192 tokenizer; and the 35 Gutenberg books have not been fetched. Either alone is more than the window had left. Nothing was committed for this task, the tree is unchanged apart from the gitignored data/vrusha.db this probe built, and no half-change exists to finish.

NEXT COMMAND, in this order:
  1. python scripts/train_tokenizer.py   (writes data/tokens/tokenizer.json, vocab 8192; without it the token floor is unmeasurable)
  2. python -m vrusha ingest --dir <the repo's markdown set> --licence MIT --json   (expect ~2,400 chunks, ~1.3 MB)
  3. fetch the 35 Gutenberg books (www.gutenberg.org measured reachable, HTTP 200) and ingest them under their own licence, recording the rejection rate with n
  4. ingest one book a second time and assert the second copy stores refs, not new chunks - the refs de-duplication proof the spec asks for, and the repo corpus cannot supply it (2,131 of 2,131 chunks hash differently)
  5. write the three units as one brain metric row with n and a 95% interval

SAFE STATE. ai-dev at this hour's commits; store restored and consistent with snapshot.json; data/vrusha.db holds the docs/ probe only and is gitignored; no task left active after the release.

### The verifier's 1480/8/0 agrees with the builder, and the green is still conditional on a file the suite does not own  ·  cycle None

From verify-2026-12-23T11-43.md, read at 12:48Z.

Agreement: fresh clone, detached at c058fb9 (10:42:13Z), 'python -m pytest tests/ -q' -> 1480 passed, 8 skipped, 0 failed, n = 1488, Wilson 95% [0.9894, 0.9973]. Cycle 8's own note claims the same 1480/8/0. The count is identical; only wall clock differs (64 s there, 83 s in the builder's run), which is machine speed.

The part that bounds what the green means: tests/test_harvest_search.py:104 calls _cfg('/tmp/x') with a fixed path. On the builder's machine its own 'curl -o /tmp/x' had left a file there and the first run was 1 failed / 1479 passed; it went green after 'rm -f /tmp/x'. The verifier's pod had no /tmp/x, so it was green for a reason the suite does not control.

So 1480/8/0 is reproducible only on a machine where /tmp/x is absent or a directory. Already queued as m0-test-tmp-path (p40); this note exists so the number is never quoted again without that condition attached.

Also recorded: the verifier found no verify- file in git and five in the Drive 03-notes room, none naming c058fb9 - the same day the builder's mirror check reports the mirror 9 cycles behind. The readers write Drive; the builder never marked it.

### Review F1 confirmed: the store's level field has no writer-side validation and already holds three kinds of value  ·  cycle None

From review-2026-12-23T11-46.md, reproduced against the store in this clone at 12:50Z.

Claim: tasks.level is documented as L1..L4, is stored as an unvalidated string, and nothing reads it. Measured on brain/state/tasks.json after import:

  L3 32, L2 1, L4 1, '3' 2, '2' 1, 'm0' 3  -> 6 rows carry a value that is not a level, out of 40.

Three of the six ('2','3','3') were written by c058fb9, three ('m0','m0','m0') by cycle 9's commit be31fdd. The writer is the hole: brain/cli.py line 114 takes --level verbatim with default L3, brain/queue.py stores it as a plain string, and no code path reads it - which is why a 1512-test suite is green with the field in this state.

Why this is a fix and not a note: the field is used by a human reader to pick work by tier, and 'm0' is a slug prefix that leaked into a level column. Six bad rows is small enough to repair exactly, and the writer check is one line.

Queued as p0-level-validation (p50): validate L1..L4 in queue.add(), normalise a bare digit to L<digit>, refuse anything else with the value named, and repair the six rows in place with a note that says which commit wrote each.

F2 and F3 of the same review are recorded, not queued as new work: F2 (a test total that does not name its tree) is already p0-tokenizer-corpus-pin and m0-suite-split-fresh-clone; F3 (a commit time that cannot be evidence of when the work happened) is queued as m0-commit-time-evidence at p40.

### PR 176 refused again at the gate: (b) has no reviewer verdict, and CI is red on a test the PR does not touch  ·  cycle None

Read at 12:45Z, cycle 10. Four conditions, measured, not assumed.

(a) suite green on the merge result: PASS locally. ai-dev (7269e83) is contained in ai-fix (24aac88), so the merge result is the ai-fix tip; a worktree at that commit ran 'python -m pytest tests/ -q' -> 1512 passed, 8 skipped, 0 failed in 65.60 s. CAVEAT: GitHub's own 'pytest (3.12)' check on this PR is FAIL, and the failing test is tests/test_tokenizer_backend.py::test_the_three_real_names_still_work, which dies on 'ImportError: cannot import name trainers from tokenizers' in vrusha/tokens/bpe.py:125. That file is not among the PR's 8 changed paths, so the red is an environment defect on the runner, not a defect this PR introduced - but the gate reads the merge result, and two instruments now disagree about the same tree. A number that depends on which pod ran it is not yet a green.

(b) the reviewer's verdict on that PR is clean: FAIL. gh pr view 176 --json reviews,reviewDecision -> reviews [], reviewDecision ''. There is no reviewer review and no reviewer comment on the PR. review-2026-12-23T11-46.md is a verdict on commit c058fb9, not on this PR. The fixer's own merge-result run is not an independent review.

(c) rebases with no conflict: PASS. merge-base(ai-dev, ai-fix) = 7269e83 = the ai-dev tip, because fcace1e merged ai-dev into ai-fix; the add/add conflict on tests/test_brain_mirror.py that blocked cycle 9 was resolved by that merge, which keeps both suites.

(d) touches nothing outside the fix it claims: PASS. 8 paths: brain/cli.py, brain/export.py, brain/guard.py, brain/mirror.py, docs/MASTER-PROMPT.md, tests/test_brain_hour_guard.py, tests/test_brain_import_check.py, tests/test_brain_mirror.py. No brain/state/*, no HANDOFF.md, no docs/schedule/current.md - the builder's pen is untouched, which is what failed on the 11:00 read.

Decision: not merged. One line posted on the PR naming (b) as the failing condition. The fixer's next move is to get an independent reviewer verdict on this PR, not another fix.

### A test that writes a fixed /tmp path fails on a dirty machine, and this hour's own curl made the machine dirty  ·  cycle None

The suite came back 1 failed / 1479 passed / 8 skipped on ai-dev at 10:5xZ, in tests/test_harvest_search.py::test_searxng_backend_parses_the_json_api. The failure was not in the code under test: the test calls _cfg('/tmp/x') and ensure_dirs then os.makedirs('/tmp/x', exist_ok=True), which raises FileExistsError when /tmp/x exists as a file rather than a directory. This hour's own curl -o /tmp/x had created exactly that file.

So the test is red or green depending on what else used /tmp/x, and exist_ok=True does not save it because exist_ok covers a directory, not a file of the same name. After rm -f /tmp/x the same suite is 1480 passed, 8 skipped, 0 failed in 83.07 s. Recorded because a suite whose result depends on an unrelated file is an instrument that can lie in both directions - and because the fix note's 1487/8 was measured on the merge result, not on ai-dev, so the two numbers are not comparable until both name their tree.

Queued as m0-test-tmp-path (priority 40): use tmp_path from pytest instead of the fixed /tmp/x. Source: this cycle's own run.

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| ingest_chunks_per_markdown_doc | 7.6468 chunks/document | 235 | [7.0931, 8.2005] |
| suite_pass_rate | 0.994624 ratio | 1488 | [0.989427, 0.997273] |
| suite_pass_rate | 0.995968 ratio | 1488 | [0.991231, 0.998151] |
| bytes_per_token_books | 2.013 bytes/token | 3 | [1.983, 2.043] |
| bytes_per_token_repo | 2.461 bytes/token | 237 | [2.446, 2.476] |
| gutenberg_chunks_per_book | 226.0 chunks/book | 3 | [96.0, 356.0] |
| docs_for_10k_at_repo_density | 1473.0 docs | 237 | [1260.0, 1775.0] |
| repo_chunks_per_doc | 8.316 chunks/doc | 237 | [6.844, 9.789] |
