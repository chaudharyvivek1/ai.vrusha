# V4 Part 71 — doubling the fact set, and the number that moved down

**Wave 146 · `vrusha/eval_sets/answers.py`, `tests/test_answer_facts.py`**

## What wave 70 made unavoidable

`answer_facts` was the headline number and the least precise one: **0.733 on fifteen questions,
interval [0.48, 0.89], width 0.41.** Wave 70 put that in the README row itself — *"±0.2 wide —
quote the two above instead"*.

**This wave grew the set.**

## The change

**15 → 31 items.** Every new fact was taken from the corpus and is checked by the existing guard:

```python
def test_every_fact_is_present_in_its_own_document():
    assert item.fact.lower() in corpus[item.document].lower()
```

Eight came from `ADDRESS.md` (`1/(1+d)`, `MAX_SEGMENT`, `Address.distance`, the CLI flags) and
eight from `ARCHITECTURE.md` (`169.254.169.254`, `NoRedirectHandler`, `_check_destination`,
`PinnedHTTPConnection`, `zlib.decompressobj`, `manifests/`, `harvest/net.py`, `tokenizer.json`).

## The measurement

| | items | accuracy | 95% interval | width |
|---|---|---|---|---|
| before | 15 | **0.733** | [0.48, 0.89] | 0.41 |
| **after** | **31** | **0.645** | **[0.47, 0.79]** | **0.32** |

**The accuracy went DOWN by 0.09, and that is the useful part.**

## Why the drop is not a regression

**0.645 sits inside the old interval [0.48, 0.89].** The fifteen-item number was never 0.733 — it
was *somewhere between 0.48 and 0.89*, and the sample happened to land high.

**Doubling the items did not make the system worse. It made the estimate honest.**

**This is the third time in this programme that a number moved because the measurement improved
rather than because the code did** (waves 55 and 62 were the others) — and the first time the
improvement was *predicted* by an interval before it happened.

## What the interval is now, and what it still is not

**±0.16, down from ±0.2.** To reach ±0.05 the set needs about **340 items** — the arithmetic from
wave 53. **31 is progress, not arrival.**

| to resolve | items needed | have |
|---|---|---|
| ± 10 points | **86** | 31 |
| ± 5 points | **340** | 31 |

## What this does not do

| limitation | why |
|---|---|
| make the check less weak | it is still a string match; a paraphrase still fails |
| settle whether 0.645 is "the" accuracy | ±0.16 |
| test the new items for ambiguity | they follow the same rule — a fact that only the right passage contains |

**The third row is a real risk and it is stated:** eight new facts are identifiers from
`ARCHITECTURE.md`, and identifiers are exactly what the identifier bonus already prefers. **The set
is now slightly more favourable to that bonus than it was.** A later wave should check whether the
new items changed the measured effect of the bonuses — this one did not.

## Checklist

- [x] **15 → 31 items**, every new fact verified in its own document (tested)
- [x] every new item says why its fact is required (tested)
- [x] **accuracy 0.733 → 0.645, interval width 0.41 → 0.32** (measured)
- [x] **the drop explained**: 0.645 sits inside the old interval, so the old number was noise-high
- [x] the items needed for ±10 and ±5 points computed: **86 and 340**
- [x] **the set's new bias named** — eight identifier facts favour the identifier bonus
