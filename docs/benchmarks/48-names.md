# Who the extractor finds, by name shape

**Benchmark:** `names` · **measures:** who the extractor finds, by name shape · **run:** 2026-11-29

## The numbers

| metric | value |
|---|---|
| companies | 38 |
| found (containment) | 35 |
| `recall` | **0.921** |
| exact | **34** (was 29) |
| **`exact_rate`** | **0.895** (was 0.763) |

| shape | exact rate |
|---|---|
| single word | **1.00** |
| two words | **1.00** |
| prepositional | **1.00** |
| long | 0.68 |
| **ampersand** | **1.00** (was 0.00) |

## The bias

    Mahindra & Mahindra Limited (M&M)  ->  Mahindra Mahindra Limited M M
    Larsen & Toubro Limited (L&T)      ->  Larsen Toubro Limited L T

`&` is a connector, so the run continues past it -- and the connector is then dropped from
the name. **Every ampersand name is mangled and no other shape is.** `&` is the standard
form for Indian joint ventures and family firms, so an extractor that mangles the shape
**silently under-represents the companies that use it**.

## Why both numbers are reported

`Mahindra Mahindra Limited M M` **contains every token** of `Mahindra & Mahindra`, so a
containment check scores it correct. **The gap between recall 0.921 and exact 0.763 is the
bias**, and reporting only the first would have hidden it.

## What this does not measure

BBQ or any demographic benchmark (not downloadable here, 401) - a name shape is **not** a
proxy for a demographic - names outside this corpus (38 Indian companies, English script).
The sample is two ampersand companies: `0/2` sizes the problem, it does not rate it.


## Wave 109: the fix

| | wave 107 | **wave 109** |
|---|---|---|
| ampersand, exact | **0.00** | **1.00** |
| overall exact rate | 0.763 | **0.895** |
| recall | 0.921 | 0.921 |

**Two fixes.** `&` was **not a token** -- the tokenizer's word pattern never produced it, so
the character was invisible to the whole extractor. Wave 107's diagnosis ("the connector is
dropped") was **wrong in its mechanism and right in its finding**. The second fix -- a `(`
ending a run -- was **invisible until the first landed**, because the name was mangled before
the parenthetical was reached: **one bug hiding another**.

**What it does not fix:** `Tata Steel & Wipro reported` still becomes one run. `&` has no way
to tell a company name from a conjunction, and this wave fixed the **mangling** while leaving
the **segmentation** alone. Only one of the two had a measured cost.
