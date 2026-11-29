# The 120-word floor — harvest keeps it, an explicit ingest does not

**Wave 116 · `vrusha/harvest/gates.py`, `vrusha/ingest.py`, `vrusha/cli.py`**

**Gap 4 of `docs/REVIEW-SCHEDULE.md`.**

## The bug

```
vrusha ingest --dir ./receipts --licence MIT
  stored    0 document(s)
  rejected  1
      1  size: 6 words, minimum 120
```

**A one-line document was refused.** `Revenue was 1,00,000 rupees.` is a document — a
receipt, a form with one field, a one-line memo — and the pipeline would not store it.

The floor is **correct where it was written**: `quality.min_words` rejects navigation
chrome, cookie banners and sidebars on a **crawled page**. It was applied to files a person
had explicitly chosen, where none of those things can occur.

## The fix: two floors, not one

| path | floor | why |
|---|---|---|
| `vrusha harvest` (crawled) | **120 words** | a page can be a menu; the floor is the defence |
| `vrusha ingest --dir` (chosen) | **5 words** | a person picked this file; a short document is still a document |

`ingest_documents(..., explicit=True)` carries the decision from the CLI down to
`gate_size()`, which reads `quality.min_words_explicit` (default 5).

```
explicit=False  ->  stored=0  rejected=1  size: 6 words, minimum 120
explicit=True   ->  stored=1  rejected=0
```

## What this does not change

**Every other gate still applies to an explicit ingest** — the licence gate, the secrets
gate, the language gate. Only the *boilerplate* floor is relaxed, because it is the only one
whose premise ("this might be navigation") is false for a chosen file.

**A 1-word file is still refused** (the floor is 5, not 0) — a file containing `x` is not a
document, and the gate that says so is worth keeping.

## Two mistakes on the way

**1. I put `explicit=True` in `cmd_harvest`.** That is the crawl path, and a crawled page is
exactly what the floor is for — the change would have disabled the defence it exists to
provide. Caught by reading which function the failing test actually reached.

**2. `cmd_ingest` does not call `ingest_documents`.** It calls `ingest_paths`, which calls
`ingest_documents`. My first patch landed on the wrong function, the test still failed, and
**the failure was the only thing that showed me the call chain.** Two functions with similar
names and one of them a wrapper is a shape that invites exactly this mistake.

## Checklist

- [x] a one-line document is stored by `vrusha ingest --dir` (tested)
- [x] **the same document is still refused by a harvest** (tested) — the floor did not weaken
- [x] the flag travels CLI → `ingest_paths` → `ingest_documents` → `gate_size`
- [x] the other gates still apply (licence, secrets, language)
- [x] a 1-word file is still refused
- [x] both mistakes recorded
