# The documentation index, generated

**Wave 89 · `tools/docs_index.py`, `tests/test_docs_index.py`, `docs/README.md`**

## The problem

`docs/README.md` said **"Sixteen documents and a changelog"**. The repository had:

| register | count |
|---|---|
| design documents | 22 |
| work logs | **51** |
| benchmark reports | **40** |

The index was last accurate around wave 31 and nothing noticed for **57 waves**, because
a hand-written index is a promise to keep it updated and nobody was checking.

## The fix: generate it, then test it

`tools/docs_index.py` builds the page from the files on disk, and
`tests/test_docs_index.py` asserts the committed file **matches what the script
produces**:

```python
def test_the_index_is_current():
    current = open("docs/README.md").read()
    assert current == module.build(), \
        "docs/README.md is stale: run `python tools/docs_index.py`"
```

**Adding a work log without regenerating now fails the suite.** That is the only kind of
index that stays true — the alternative is remembering, and this project's record on
remembering is 57 waves.

Two more tests check that every work log and every benchmark report is **linked**, so a
document can exist without being reachable.

## What the page now says

Three registers, because the repository has three kinds of document and they answer
different questions:

| register | holds | count |
|---|---|---|
| `docs/*.md` | **design** — what a subsystem is and why | 22 |
| `docs/work/` | **evidence** — what a wave built, what broke, what is next | 51 |
| `docs/benchmarks/` | **numbers** — one report per subsystem, with method | 40 |

> A design document without a work log is a plan nobody ran. A work log without a
> benchmark is a claim nobody measured.

Work logs are split into **the numbered parts** and **everything else** (corpus work,
refactors, comparisons), because `part-06-docx.md` and `multistep-second-corpus.md`
answer different questions and a flat list of 51 hides that.

## Errors found and fixed

**One, and it is the same class as wave 87:** the first generation produced
`| [ADDRESS.md](ADDRESS.md) | The address |` — a heading that was truncated in the
source. The title comes from the document's own `# ` heading, so **the index is only as
good as the headings**; a document with a vague heading gets a vague line. Not fixed
here (it would mean rewriting 22 documents' first lines), and worth knowing.

## What this does not do

| limitation | why |
|---|---|
| check that a link resolves | the names come from the directory, so they resolve by construction |
| summarise a document | it takes the title, not the content |
| order by importance | alphabetical within each register |
| generate `work/README.md` | that checklist is hand-maintained and carries `[x]` state |

## Checklist

- [x] the index is generated from the files (tested)
- [x] **a stale index fails the suite** (tested)
- [x] every work log is linked (tested)
- [x] every benchmark report is linked (tested)
- [x] `--check` mode for CI or a pre-commit hook (tested)
- [x] the three registers explained, with counts
- [x] the "titles come from headings" weakness written down
