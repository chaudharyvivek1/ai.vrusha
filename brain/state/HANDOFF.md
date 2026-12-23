# Handoff — 2026-12-23T14:38:50Z

**Goal.** A CPU-only AI ecosystem: a small transformer (8M/35M/90M presets) that composes answers from retrieved passages. Facts live in the store, not the weights. Everything runs on 2 cores and 2 GB of RAM with no GPU.

| | |
|---|---|
| last cycle | 12 |
| open tasks | 11 |
| done | 9 |
| failed | 1 |
| notes | 47 |
| blobs / addresses | 0 / 0 |

## What the last hours did

- **cycle 12** · done · hour-14 — p0-composition-metric done: the four-way gap is now a committed metric on one symmetric instrument — ceiling 0.3636 n=110 [0.2798,0.4567] vs answer 0.2818 n=110 [0.2062,0.3722], selection_loss 0.2250 n=40 [0.1232,0.3750]; wave 176's 0.806 retired as an instrument artefact; PR 176 refused at the gate on (a),(b),(c); 4 notes, 4 metrics, 3 tasks, suite 1504/8/0 of 1512
- **cycle 11** · failed · hour-13 — m1-ingest-10k failed on one clause: three-unit floor met (16,324 unique chunks / 54.2 MB / 27.6M tokens n=200 CI [27.14M,28.11M]) with 67 Gutenberg books + 237 repo docs and the 8192 tokenizer trained, but the refs proof refuted ingest de-duplication (398 duplicate chunk rows) and the repo sub-floor is 12 short of a stale absolute; two follow-up tasks queued; suite 1488 passed / 6 skipped
- **cycle 10** · abandoned · hour-12 — m1-ingest-10k carried over at the books half: repo-half probe measured 7.65 chunks/doc over n=235 [7.09,8.20] in 3.4 s, token floor unmeasurable without data/tokens/tokenizer.json; PR 176 refused at the gate on (b) no reviewer verdict; plan-12-27 committed as current.md; suite 1486 passed / 8 skipped

## Next task

- `m0-export-escalate-register` — Make 4fb13ca's dead-end register and SCOPE.md visible in the store (priority 66, 0 attempt(s))

review-2026-12-23T06-48 returned blocked on 4fb13ca: docs/SCOPE.md and the dead-end register were committed with no cycle, no note and no export, so no store table mentions them; review-07-52 re-checked at 7394e8c and it still holds (`git grep -ilE 'escalat|dead.end|SCOPE' <sha> -- brain/state/` is empty). Done means a brain note that names the escalate verb, the dead-end register and docs/SCOPE.md, the approaches table carrying the dead ends the notes already hold, a cycle, an export, and a test that asserts the note and the approach rows exist. Do not re-commit the files: they are already on the branch; what is missing is the store's knowledge of them.

## Blocked — decide one of these this hour

A blocked task is a decision owed. Escalate it with a different way, fail it
with the list of what you ruled out, or say in a note why it must wait. What it
must not do is sit here for a week.

- `m0-paste-guard-into-cron` — Paste the STEP 1 guard line into the live builder cron
  - why: Blocked, not failed: docs/MASTER-PROMPT.md rev 7 carries the STEP 1 guard line and brain/guard.py is tested, but the live builder cron still has no guard, and this lane has no cron tool and may never edit a cron. A person or the master lane must paste STEP 1 of docs/MASTER-PROMPT.md rev 7 verbatim (validated against docs/LANES.md section 6 guardrail 2) and record the applied text in a plan- note. Held at the head of the queue it starves the builder; see note queue-head-not-builder-work.

_25 more task(s) in the backlog, promoted automatically as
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
- `m0-summary-note-count` · pending · A cycle summary must separate notes from reader-derived notes

## Newest notes

### A carry-over note named a release time 3m26s before it happened — the note is the field the next hour trusts  ·  cycle None

From review-2026-12-23T13-49.md F2, checked against the store: note 42 was created at 12:42:18Z and its body says 'Cycle 10, claimed 12:41Z, released 12:47Z', while cycle 10 ended at 12:43:32Z and the commit carrying the note is 12:43:34Z. The release did happen; the time the note names could not have. docs/LANES.md section 3 makes the note the mechanism that carries 'where it stopped, what is safe, what to run next', so a note that misdates its own release gives the next hour a wrong starting point for the one field it is authoritative on. The substance of that note (books half, 7.65 chunks/doc probe, tokenizer absent) is not in doubt. Queued as m0-note-release-time (p40): write the release time from the store's own ended_at after the release, not from the clock before it.

### verify-13-53 agrees with cycle 10 at 6a54375, and names the /tmp/x condition the green depends on  ·  cycle None

From verify-2026-12-23T13-53.md, read at 14:35Z. Fresh clone, detached at 6a54375 (12:46:51Z), python -m pytest tests/ -q -> 1486 passed, 8 skipped, 0 failed of 1494, Wilson 95% [0.9895, 0.9973], identical to cycle 10's own claim. Two bounds it states and this hour repeats: (1) neither commit in that hour touched code or tests, so the agreement is a check on the state export, not evidence that a code change is green; (2) the suite is still path-dependent -- tests/test_harvest_search.py:104 calls _cfg('/tmp/x'), so the run is green only where /tmp/x is absent or a directory, and verify-11-43 recorded the red on a machine where a file sat there. m0-test-tmp-path (p40) is the fix and it is still backlog.

This hour's own suite, for the record: 1504 passed, 8 skipped, 0 failed of 1512 in 64.42 s, Wilson 95% [0.9896, 0.9973], run after rm -f /tmp/x so the condition above is satisfied.

### The mirror mark lives in brain.db, so 'mirror for cycle N confirmed' is false in every clone — third hour, now queued  ·  cycle None

From review-2026-12-23T13-49.md F1, reproduced in this hour's clone before any work: brain/state/snapshot.json carries counts and sha256 for seven files, and NOT the meta keys mirrored_cycle / mirrored_at. Those two live in brain.db, which .gitignore:3 (*.db) excludes, so the mark cannot travel.

Measured this hour, before the cycle opened: python -m brain mirror check -> {mirrored_cycle: 0, latest_cycle: 11, behind: 11, mirrored_at: never}, exit 1. Eleven cycles have been uploaded to Drive and none has ever been marked, because the mark is written into a file no commit contains.

Consequence: the commit message 'state: mirror for cycle N confirmed' is a claim a fresh clone contradicts, and it has been committed four hours running (cycles 7-11). The uploads are real -- 02-cycles/ and 06-metrics/ledger.csv on Drive show them -- so this is a false sentence, not lost work.

Queued as m0-mirror-mark-export (p50), the fix the review names: carry mirrored_cycle and mirrored_at through brain/export.py into the snapshot and restore them in import, OR make mirror check compare the store's newest cycle against the newest 02-cycles/ file on Drive. Until one lands, the honest commit message is 'mirror uploaded, mark not carried'.

This hour's own mirror is uploaded through the Google Drive tool, not the folderhost endpoint: https://resolution-introductory-eye-squad.trycloudflare.com refused CONNECT with 502 on three attempts at 14:31Z, so the trycloudflare tunnel is down and the Drive MCP is the working route. Recorded because the next hour should not spend its first ten minutes re-diagnosing it.

### The composition gap under one instrument: ceiling 0.364, answer 0.282, and wave 176's 0.806 was an instrument artefact  ·  cycle None

Cycle 12, p0-composition-metric. Committed: vrusha/composition.py, scripts/composition_metric.py, tests/test_composition_metric.py (18 tests), and a section in docs/EVALUATE.md.

THE INSTRUMENT. Both halves now ask the same question of a string: does the item's verified 'fact' occur, after SQuAD normalisation (lower-case, punctuation to space, a/an/the dropped), as a CONTIGUOUS run of whole tokens? 'Found' asks it of build_context(retrieval.hits) at top_k=8 -- the text the composer is actually handed -- and 'said' asks it of Answer.text. Wave 176 used all(word in chunk_text) over eight CONCATENATED chunks on one side and a two-sentence answer on the other, which is why its 0.806 ceiling is not comparable to its 0.408 answer rate.

MEASURED (python scripts/composition_metric.py, hash embedder, 225 documents ingested from docs/, docs/work/, docs/benchmarks/, 4.7 s wall clock, 110 items):
  ceiling           0.3636   n=110  95% [0.2798, 0.4567]   (40 items: fact present in the shown context)
  answer_rate       0.2818   n=110  95% [0.2062, 0.3722]   (31 items: answer contains the fact)
  selection_loss    0.2250   n= 40  95% [0.1232, 0.3750]   (9 of the 40 founds were dropped)
  buckets           found_and_said 31 | found_and_dropped 9 | missed_and_said 0 | missed_and_dropped 70
  aliases           0 items carry an alias yet, so strict == tolerant; the column exists and is tested.

WHY 0.364 AND NOT 0.806. Two candidate causes, and the diagnostic separates them. A second pass on the same store measured, per item, whether the item's own document was among the 8 retrieved chunks: 63 of 110 had it, and 40 of 110 had the fact in the shown context. Of the 63 documents retrieved, 29 yielded the fact and 34 did not -- the document was in the window but the chunk holding the fact was not, because 8 chunks spread over a 225-document corpus rarely include the right paragraph. So the ceiling is low for two reasons at once: retrieval misses the document 47 times in 110, and when it lands on the document it usually lands on the wrong chunk. The instrument change is the part that is proved: a keyword-union over 8 concatenated chunks cannot be compared with a two-sentence answer, and the research lane's falsification test ('found-in-union is overstating') is now measured rather than asserted.

CAVEAT THAT MUST TRAVEL WITH THE NUMBER. 11 of the 40 founds are NOT attributable to the item's own document -- the fact string occurs in the context but the named document is not among the 8 hits (shared boilerplate, or the same string in a sibling doc). So 0.364 is an upper bound on 'found in the right place'. Queued as m0-composition-found-elsewhere (p40): report found_in_own_document beside found_in_window. Also: this is the HASH embedder (model2vec absent), so the number is a floor for this instrument, not the comparable figure.

WHAT MUST NOT BE SAID AGAIN. '80.6% ceiling vs 40.8% answer, so the composer loses half of what it is handed' is retired. Under one instrument the loss among founds is 9 of 40 (0.225, n=40, [0.123, 0.375]), and 70 of the 110 misses are retrieval's, not the composer's. The composer's loss is real but it is a fifth of what it was handed, not a half.

THE SCRIPT IS COMMITTED, which is the part wave 176 could not do: its measurement lived in a wave note with no code, so the number could not be re-run. scripts/composition_metric.py builds its own store in a temp dir and prints every rate with n and a Wilson 95% interval.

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

## Recent numbers

| metric | value | n | 95% interval |
|---|---|---|---|
| suite_pass_rate | 0.994709 ratio | 1512 | [0.9896, 0.9973] |
| composition_selection_loss | 0.225 ratio | 40 | [0.1232, 0.375] |
| composition_answer_rate | 0.2818 ratio | 110 | [0.2062, 0.3722] |
| composition_ceiling | 0.3636 ratio | 110 | [0.2798, 0.4567] |
| ingest_chunks_per_markdown_doc | 7.6468 chunks/document | 235 | [7.0931, 8.2005] |
| suite_pass_rate | 0.994624 ratio | 1488 | [0.989427, 0.997273] |
| suite_pass_rate | 0.995968 ratio | 1488 | [0.991231, 0.998151] |
| bytes_per_token_books | 2.013 bytes/token | 3 | [1.983, 2.043] |
