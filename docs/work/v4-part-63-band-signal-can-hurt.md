# V4 Part 63 — a signal in the density band that makes things worse

**Wave 137 · `vrusha/generate/compose.py`, `vrusha/answer.py`, `vrusha/config.py`,
`tests/test_proper_bonus.py`**

## The last untested prediction

Wave 60's density table listed **two** candidates in the 20–70% band:

| signal | density | tested by |
|---|---|---|
| `has_year` | 49.9% (Wikipedia) | wave 61–62 → **works**, p < 0.0001 |
| **`has_rare_proper_noun`** | **34.5% (docs)** | **this wave** |

## The result, and it is a regression

| proper bonus | accuracy | b | c | p |
|---|---|---|---|---|
| **0.0** | **0.193** | — | — | — |
| 0.5 | **0.138** | **32** | **10** | **0.0012** |
| 1.0 | 0.115 | 42 | 11 | **< 0.0001** |
| 2.0 | 0.115 | 43 | 12 | 0.0001 |

**Significant at every weight, in the wrong direction. 42 questions broken against 11 fixed.**

**This is the first signal in the series that actively hurts** — and it is in the band that the
rule allows.

## Why it hurts

**A capitalised name fires on the same sentences as the identifier bonus.**

```
`http.rate_per_host` defaults to one request per second per host.
```

**That sentence has both** a capitalised word and an identifier. The proper-noun bonus adds to
sentences the identifier bonus already prefers — and, worse, **it also adds to sentences the
identifier bonus does not**, which are precisely the ones that do not answer the question.

**The two bonuses compete, and the weaker one dilutes the stronger.**

## The rule, after three tests

Wave 59 said: *a bonus helps when it fires on a minority of candidates.*

**Wave 63 shows that is not enough.** A signal must:

1. **fire on a minority** — otherwise it moves every candidate equally (wave 59)
2. **be what the question asks for** — otherwise it ranks on something irrelevant (wave 61's
   hypothesis, confirmed here)
3. **not compete with a better signal** — otherwise it dilutes it (this wave)

**Condition 3 is the new one, and it is the one that costs accuracy rather than just failing to
help.**

## Why wave 61's instinct was right, even though its conclusion was wrong

**Wave 61 argued density was "necessary but not sufficient".** Wave 62 showed its *evidence* was
too weak, and the rule held. **This wave shows the instinct was right for a different reason** —
not the questions, but the competition.

**Two waves reached the same refinement from opposite directions, and only one had the data.**
That is what makes the refinement believable now.

## What this does not do

| limitation | why |
|---|---|
| prove proper nouns are useless | they may help on a corpus with no identifiers — untested |
| test `has_rare_proper_noun` on Wikipedia | density 74.5%, outside the band |
| remove the signal | it is kept, **off by default**, with the measurement in the code |

**The second row is the honest gap.** The one corpus where a proper-noun signal would have room
to work is the one where it is too dense to rank. **Two conditions that cannot both be met by this
signal, which is a reason to stop trying it rather than a reason to tune it.**

## Checklist

- [x] **the last band candidate tested** — and it is a regression (tested)
- [x] **0.193 → 0.138, b=32, c=10, p=0.0012** — significant at every weight (tested)
- [x] **off by default**, with the numbers in the config comment (tested)
- [x] **the regression recorded in the code itself**, not only in a work log (tested)
- [x] the mechanism named: **the two bonuses fire on the same sentences and compete**
- [x] the rule extended to three conditions, with the new one marked as new
- [x] the honest gap: the corpus where it could work is the corpus where it is too dense
