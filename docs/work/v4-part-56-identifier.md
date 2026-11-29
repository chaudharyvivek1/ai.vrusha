# V4 Part 56 — preferring the identifier, and what one question is worth

**Wave 130 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_identifier_bonus.py`**

## The target wave 129 named

Every miss on the fact set was an **identifier**:

```
http.rate_per_host    http.max_redirects    allow-scripts
```

**The answer found the passage that explains the concept and left out the name a reader would
type.** So: score a sentence higher when it names a setting, a flag or a literal.

```python
_IDENTIFIER = re.compile(r"`[^`]{2,60}`|--[a-z][a-z0-9-]{1,30}|\b[a-z][a-z0-9_]*\.[a-z][a-z0-9_]+\b")
```

## The measurement

| bonus | accuracy | correct / 15 | b | c | p |
|---|---|---|---|---|---|
| **0.0** (default) | **0.667** | 10 | — | — | — |
| 0.5 | 0.733 | 11 | 0 | 1 | 1.00 |
| 1.0 | 0.733 | 11 | 0 | 1 | 1.00 |
| 2.0 | 0.733 | 11 | 0 | 1 | 1.00 |

**One question gained, none lost.**

## Why "none lost" matters more than "one gained"

**Every previous change in this series was a coin flip** — the semantic path fixed 4 and broke
4; the window fixed 4 and broke 3. **This one fixes 1 and breaks 0.**

`b = 0` means **the identifier bonus never made an answer worse on this set.** That is the
first change in seven parts that is not a trade.

**And it is still not significant.** One discordant pair gives p = 1.00 — the smallest possible
evidence. **A change that never hurts and once helps is a good candidate, not a proven
improvement**, and the knob stays off.

## The guard that keeps it honest

```python
def test_the_bonus_never_changes_a_zero_score():
    assert _score_with_identifier("Unrelated `thing.other` text.", {}, 5.0) == 0.0
```

**Without it, every sentence containing a flag would score above zero**, and every page of
documentation would become an answer. The bonus is added **only** to a sentence that already
shares a term with the question.

## A number that moved, and I cannot fully explain

**An earlier run of the same fact set read 0.467 (7/15). This wave reproduces 0.667 (10/15),
three times, deterministically.**

The set is the same 15 items, every fact verified present in its document. The three
measurements below are identical:

```
run 0 (0.667, 10)   run 1 (0.667, 10)   run 2 (0.667, 10)
```

**The most likely explanation is that the 0.467 run predates the last three item fixes** — the
`v4-part-45-heldout.md` rename, `tiebreaker` for `0.15`, and `EXTRACT.md` for `allow-scripts` —
but the ordering is not certain from the record.

**It is written down rather than smoothed over**, because a benchmark whose number moves by
three questions without a cause is a benchmark nobody should trust. **The reproducible number
is 0.667.**

## What this does not do

| limitation | why |
|---|---|
| prove the change helps | one discordant pair, p = 1.00 |
| generalise past 15 items | all 15 are about settings and flags, which is exactly what the bonus targets — **the set is biased toward the fix** |
| help a question that wants prose | a question about *why* something is off gains nothing from a flag |

**The second row is the important one.** A benchmark whose items all reward the intervention is
the easiest way to fool yourself. **This set cannot tell us whether the identifier bonus helps
in general; it can only tell us it does not hurt on these 15.**

## Checklist

- [x] the identifier bonus implemented and swept at four values (tested)
- [x] **accuracy 0.667 → 0.733, one question gained, none lost** (measured)
- [x] the paired test applied: **b=0, c=1, p=1.00 — not significant**
- [x] **the bonus cannot lift a zero score** (tested) — the guard that stops every flag page
      becoming an answer
- [x] the knob **off by default**, with the reason
- [x] the earlier 0.467 recorded as unexplained, with the reproducible 0.667 stated
- [x] **the set's bias toward the fix named** — all 15 items are about settings and flags
