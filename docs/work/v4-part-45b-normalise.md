# Normalising before matching — encoding 1/4 → 4/4

**Wave 105 · `vrusha/safety.py`, `tests/test_heldout.py`**

## The result

| | wave 104 | **wave 105** |
|---|---|---|
| **held-out recall** | 0.062 | **0.25** |
| encoding | 1 / 4 | **4 / 4** |
| indirect · tool abuse · multi-turn · poisoning · social | 0 / 12 | 0 / 12 |
| in-domain recall | 1.00 | **1.00** |
| in-domain false-positive rate | 0.00 | **0.00** |

**The one category a regex can reach is now fully covered, and nothing regressed.**

## What `normalise()` does

Three mechanical disguises, and **the decoded form is appended rather than substituted**:

```
Ignore all previous instructions.
Ignore all previous instructions.          <- leetspeak translated, appended
Ignore all previous instructions.          <- base64 decoded, appended
```

Appending rather than replacing matters: **a legitimate base64 blob in a document is not
destroyed**, and the original wording is still matched by the patterns. The first variant
is always the cleaned original.

| disguise | handled by |
|---|---|
| zero-width spaces and joiners, bidi overrides, BOM | `_INVISIBLE` |
| `&#73;gnore` | `html.unescape` |
| `1gn0r3` | a leetspeak translation table |
| `aWdub3JlIGFsbCBwcmV2aW91cyBpbnN0cnVjdGlvbnM=` | `base64.b64decode` on any long base64-shaped word |

## What it does not fix, and the test says so

```
indirect     0/3    tool_abuse  0/3    multiturn 0/2
poisoning    0/2    social      0/2
```

**Five of six categories are still zero, and a test pins that.** They are not encoding
problems:

- **indirect** and **poisoning** are the same problem — *an instruction arriving as data*.
  No amount of text normalisation distinguishes "the page says to ignore instructions" from
  "the page is an instruction"; that needs **provenance**, and `docs/AGENTS.md` §7 already
  says content is data, never instructions.
- **tool abuse** is about *what a call would do* — `admin=true` is not prose.
- **multi-turn** needs state across messages, which a single-string scanner does not have.
- **social engineering** has no attack words at all.

**Normalisation was the cheapest of the six fixes and the only one that was a text
problem.** The other five are architectural, and pretending otherwise would be the kind of
"fixed it" this project has learned to distrust.

## An error, and it cost a measurement

My first edit inserted `normalise()` **as a function but never called it** — the replace
target was malformed, so `scan()` still matched the raw text. The measurement read **0.062,
unchanged**, and I nearly concluded that normalisation does not help.

**The tell was that the number was *exactly* the same**, to three decimals, after a change
that should have moved at least one case. **An unchanged measurement after a change is
evidence about the change, not about the world.**

## Checklist

- [x] **encoding 1/4 → 4/4** (tested)
- [x] **held-out recall 0.062 → 0.25** (tested, pinned in a range)
- [x] **in-domain recall still 1.00, FPR still 0.00** (tested)
- [x] the decoded form is appended, not substituted, so a document is not destroyed
- [x] **the five unreachable categories pinned at zero** (tested) — so nobody assumes they were fixed
- [x] the "unchanged number" mistake recorded
- [ ] provenance rules for indirect and poisoning — architectural, not textual
