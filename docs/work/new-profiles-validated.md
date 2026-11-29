# The seven new profiles, validated against a sentence each

**Wave 151 · `tests/test_new_profiles.py`**

## The hypothesis wave 149 left open

> **"Seven profiles were added from linguistic knowledge, not from measured text. A profile that has
> never seen a sentence is a hypothesis."**

**This file turns it into a check.**

## The result — all correct

| language | detected | confidence |
|---|---|---|
| Telugu | **te** | 0.60 |
| Kannada | **kn** | 0.60 |
| Malayalam | **ml** | 0.70 |
| Gujarati | **gu** | 0.70 |
| Punjabi | **pa** | 0.70 |
| Odia | **or** | 0.60 |
| Assamese | **as** | 0.50 |

## And the pairs that share a script

**These are the ones a profile can get wrong**, and the ones worth testing:

| pair | script | detected |
|---|---|---|
| Hindi | Devanagari | **hi** (0.52) |
| Marathi | Devanagari | **mr** (0.55) |
| Bengali | Bengali block | **bn** (0.50) |
| Assamese | Bengali block + ৰ ৱ | **as** (0.50) |

**A profile that detects Telugu is easy** — the script is unique. **One that separates Assamese from
Bengali is the actual claim**, and it holds: the marker sets differ, and a test asserts they do.

## What this proves, and what it does not

| proved | not proved |
|---|---|
| the markers **discriminate** on a real sentence | that detection is **accurate on real text** |
| the shared-script pairs separate | that a long document is classified correctly |
| every natural profile has markers and stopwords | that the stopwords are **complete** |

**One sentence per language is not a corpus.** A profile could pass this and still fail on a page of
prose with a different register — **and the test file says so in its own docstring**, because a test
that overstates what it shows is worse than no test.

## Why this was worth a wave

**Wave 149 shipped seven hypotheses.** This wave tested them, found no failures, and left a
reproducible check behind.

**A hypothesis that passes is still a hypothesis that was tested** — and the difference between the
two is the whole point of this programme.

## Checklist

- [x] **all seven new languages detected correctly** (tested)
- [x] **the shared-script pairs separate**: hi/mr and bn/as (tested)
- [x] Assamese and Bengali marker sets are asserted to differ (tested)
- [x] every natural profile has markers and stopwords (tested)
- [x] **the limit stated in the test's own docstring** — one sentence is not a corpus (tested)
