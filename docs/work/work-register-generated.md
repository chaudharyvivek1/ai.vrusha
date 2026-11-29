# The work register: status by hand, list generated

**Wave 118 · `tools/docs_index.py`, `docs/work/README.md`, `tests/test_docs_index.py`**

**Gap 2 of `docs/REVIEW-SCHEDULE.md`.**

## What was wrong

```
work logs on disk:      79
linked from the register: 0
```

**`docs/work/README.md` listed the forty numbered parts and nothing else.** Every wave log
from 65 onward — the corpus work, the refactors, the V4 measurements, the fixes — was
**on disk and unreachable** from the one page that is supposed to be the register.

The checklist was accurate about *status* and silent about *everything else*.

## The fix: split what is generated from what is judgement

| part of the page | who writes it | why |
|---|---|---|
| the `[x]` / `[~]` status of the forty parts | **hand** | it is a judgement, and no file on disk records it |
| **the list of every work log, grouped** | **generated** | it is a fact, and a fact can be derived |

`tools/docs_index.py` now writes an appendix between two markers:

```markdown
<!-- generated: work logs, do not edit below -->
…every log, with its own title…
<!-- end generated -->
```

**The markers matter**: the hand-written status sits above them and is never touched, so
regenerating cannot destroy the judgement the file exists to record.

## The guard, and it is the same shape as the other two

```python
def test_every_work_log_is_linked_from_the_register():
    missing = [name for name in … if f"({name})" not in register]
    assert not missing
```

**Wave 89 guarded `docs/README.md`; wave 117 guarded the top-level `README.md`; this guards
the third register.** All three now fail on a document nobody can reach.

A second test asserts `build_work()` is **contained** in the file — so adding a log without
regenerating fails. A third asserts the hand-written status still exists and **comes before**
the generated block, so a future edit cannot delete the judgement by "cleaning up".

## Two mistakes on the way

**1. The new functions landed after `if __name__ == "__main__"`.** Appending to a script puts
code below the line that runs `main()`, so `write_work` was not defined when `main()` called
it — `NameError`. **A script with its entry point in the middle is a trap**, and this file
had one.

**2. `--check` would have reported stale forever.** The first version compared
`build_work()` against the whole file, which contains the hand-written status too, so it
could never match. Fixed to check **containment**.

## What this does not do

| limitation | why |
|---|---|
| generate the `[x]` status | it is judgement; a file's existence does not mean a part is done |
| check that a work log's *content* is honest | that is what the benchmarks are for |
| order by importance | alphabetical within each group |

## Checklist

- [x] **every work log is linked** (tested) — 79 of them
- [x] the appendix is regenerated and the check fails when stale (tested)
- [x] **the hand-written status survives and comes first** (tested)
- [x] the two mistakes recorded
- [x] `docs/README.md` and `docs/work/README.md` are now both generated where they can be
