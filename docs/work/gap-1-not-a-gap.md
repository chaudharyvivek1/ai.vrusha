# Gap 1 was not a gap

**Wave 121 · `tests/test_gitignore.py`, `docs/REVIEW-SCHEDULE.md`**

## What wave 114 reported

> *"`vrusha.egg-info/` exists in the working tree (not committed) — a `pip install -e .`
> artifact"*, severity **cosmetic**.

## What is actually true

```
.gitignore:20:*.egg-info/    vrusha.egg-info/SOURCES.txt
tracked egg-info files: 0
working tree after pip install -e .: clean
```

**The rule was already there, it already worked, and nothing was ever committed.** The
directory's presence in a working tree is what `pip install -e .` does — it is correct
behaviour, not a finding.

## Why this is worth a wave to say

**A false gap is not harmless.** It spends attention on nothing, and it teaches the reader
that the audit list is noise — so the *real* gaps get skimmed. Six of the eight were real;
this one was me reading a directory listing and calling it a defect.

**The audit's own lesson, inverted:** every other wave in this session found a bug by
checking a claim. This one found that a claim *in my own audit* was wrong, and the check was
`git check-ignore` rather than a memory of what `.gitignore` probably said.

## What replaced it

`tests/test_gitignore.py` — four tests, so the claim is checkable rather than remembered:

| test | what it pins |
|---|---|
| nothing from `egg-info` is tracked | the artefact never lands in history |
| the rules cover `egg-info` | `git check-ignore` agrees with the file |
| the rules cover `__pycache__`, `.pytest_cache` | the usual noise |
| **no database is tracked** | `data/` holds the SQLite store; **a committed database is a committed corpus** |

## The gap list, final

| # | gap | state |
|---|---|---|
| 1 | `egg-info` in the tree | ❌ **was never a gap** — the rule worked |
| 2 | work register drift | ✅ closed (wave 118) |
| 3 | no CLI end-to-end test | ✅ closed (wave 115) — found gap 9 |
| 4 | the 120-word floor | ✅ closed (wave 116) |
| 5 | `&` segmentation | ✅ closed (wave 120) |
| 6 | no third corpus | ✅ closed (wave 119) — found the capitalisation limit |
| 7 | PowerPoint untested | **open** — needs a file this sandbox cannot produce |
| 8 | README predates 100 waves | ✅ closed (wave 117) |
| 9 | `doctor` exit code | ✅ closed (wave 115) |

**Six real gaps closed, one false, one still open for want of a file.**

## Checklist

- [x] the false gap corrected in the schedule, not quietly dropped
- [x] `git check-ignore` used as the evidence, not a memory
- [x] four tests so the ignore rules stay correct (tested)
- [x] **no database is tracked** — the one that would actually matter
- [x] the reason a false gap costs something written down
