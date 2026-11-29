# Seven more languages, a user profile directory, and the Drive export

**Wave 149 · `vrusha/languages/`, `tools/drive_export.py`, `docs/DRIVE-SYNC.md`**

## The languages

**27 profiles, 12 natural** (was 20 / 5). Added: **Telugu, Kannada, Malayalam, Gujarati, Punjabi,
Odia, Assamese.**

Each carries its own stopwords, markers, script and a grammar note that says what a tokenizer must
not get wrong:

| language | the note that matters |
|---|---|
| Malayalam | **no danda** — prose uses the full stop |
| Assamese | the letters **ৰ and ৱ** separate it from Bengali, which shares the block |
| Punjabi | **Gurmukhi only**; Shahmukhi is Arabic script and needs its own profile |
| Gujarati | Devanagari's cousin **without the headstroke** — a different script, similar markers |

**These are honest limits, stated in the profile.** A profile that claimed to detect Shahmukhi
Punjabi would be wrong, and the note says so instead.

## The registry was data-driven but not extensible

It already globs `profiles/*.json` — **adding a file adds a language**. What it could not do is
**accept one from a user**, because the only directory it read was the one inside the package.

```python
Registry.load(extra=[user_profile_dir(cfg)])
```

**`extra` directories are read after the built-in ones and override by code**, so a user can replace
a stopword list without editing an installed package. **That is the difference between
"data-driven" and "extensible".**

**And the cache key now includes the extra directories** — a cache that hides a newly added profile
is worse than no cache.

## The Drive export

Three zips, rebuilt by `python tools/drive_export.py --build`:

| file | what |
|---|---|
| `1-database.zip` | the working database — built, not committed |
| `2-docs.zip` | 105 work logs, 58 benchmark reports, 30 design documents |
| `3-code.zip` | source, tests, benchmarks, tools, config, examples |

**`--check` exits 1 when an export is older than the source it was built from.**

> **A folder that is meant to be current is worse than one that never claimed to be.** The README
> claimed "249 tests" for sixty waves and nobody noticed, because nothing compared it to the suite.

**`drive-export/` is git-ignored, and a test asserts it** — otherwise the zips land in the
repository and the whole exercise is circular.

## What this does not do

| limitation | why |
|---|---|
| upload automatically | the tool has no standing credential for the user's Drive; **build and check are automated, upload is not** |
| detect Shahmukhi Punjabi | a different script, a different profile |
| test the new profiles against real text | no corpora in those languages here — **the markers are unvalidated**, and that is stated |
| put the database in git | a committed database is a committed corpus |

**The third row is the honest limit.** Seven profiles were added from linguistic knowledge, not from
measured text. **A profile that has never seen a sentence is a hypothesis.**

## Checklist

- [x] **+7 natural languages, 27 profiles total** (tested by the registry tests)
- [x] each new profile states what a tokenizer must not get wrong
- [x] **`extra` directories load and override** (tested)
- [x] **the cache key includes the extra directories** — a new profile cannot be hidden by it
- [x] **`--check` reports a stale export** (tested)
- [x] **`drive-export/` is ignored** (tested) — the export cannot leak into the repository
- [x] **the unvalidated profiles are named as unvalidated**
