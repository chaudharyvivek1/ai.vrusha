# A fillable PDF form

**Benchmark:** `pdf_form` · **measures:** a fillable form: readable and visible · **run:** 2026-11-28

## The numbers

| metric | value |
|---|---|
| `write_ms` | 1.29 |
| `fields` | 10 |
| **`readable`** | **10** |
| **`visible`** | **10** |

## Why there are two flags

A field's `/V` is what a **program** reads. Its `/AP` (appearance stream) is what a
**person** sees. Set the value alone and most readers draw nothing: the field looks
empty while reporting its value correctly to code.

`readable` counts what a reader returns; `visible` counts what appears in the rendered
page text. **A form that scores 10 and 0 would be a form that lies**, and the benchmark
would say so rather than reporting a fast write.

## What it does not measure

Filling an existing PDF. This is a form **writer**, not a form **filler** -- editing
someone else's PDF needs a parser that preserves the parts it does not understand.
