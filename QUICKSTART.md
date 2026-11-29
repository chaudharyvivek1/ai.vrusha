# Quickstart — run this in five minutes

**Everything below was run on a fresh clone before this file was written.** If a command
here fails, that is a bug in this file, not in your setup.

## 1. What this is

A **retrieval engine** — it turns documents into a searchable store and answers questions
from it, with citations. It runs on a CPU, needs no GPU, and needs no model to start.

| it does | it does not |
|---|---|
| store documents in **one SQLite file** | generate free-form text with an LLM |
| find passages by meaning **and** by keyword | train a model (that needs `torch`, 2 GB) |
| answer with citations back to the source | browse JavaScript-rendered pages (needs a browser) |
| read `.docx`, `.xlsx`, `.pptx`, PDF | read scanned images (needs Tesseract) |

## 2. Install

```bash
git clone https://github.com/chaudharyvivek1/ai.vrusha
cd ai.vrusha
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e .
```

**That is the whole install.** `numpy` and `tokenizers` come with it — nothing else.

Optional extras, and what each unlocks:

```bash
pip install model2vec          # better embeddings: +0.11 nDCG, and 47x faster than the fallback
pip install Pillow pymupdf     # read images and PDFs
pip install torch              # train and generate (2 GB; not needed for search)
pip install vrusha[ocr]        # + the `tesseract` binary, for scanned pages
```

## 3. Check the machine

```bash
vrusha doctor
```

```
  [ok  ] python           3.12.16 on Linux x86_64
  [ok  ] sqlite           3.40.1
  [ok  ] sqlite fts5      available
  [ok  ] numpy            2.5.5
  [FAIL] torch            not installed
                          -> harvest/store/query/tokenize work; train and generate do not
  [ok  ] rules            55 rules across 10 levels
  [ok  ] store            not created yet
```

`[FAIL]` on `torch` is normal and does not block anything you need — **and the command
still exits 0**, so `vrusha doctor && vrusha ingest …` works on a machine without it. Only a
*required* check failing (python, sqlite, numpy) makes `doctor` exit 1.

## 4. Put something in it

```bash
mkdir -p ~/my-docs && cp docs/*.md ~/my-docs/     # any folder of .md/.txt/.docx/.xlsx/.pptx/.pdf
vrusha ingest --dir ~/my-docs --licence MIT
```

```
  stored    24 document(s), 273 chunk(s), 273 embedded
  rejected  1
      1  secrets: 1 secret-like string(s) found
```

**`rejected` is not an error** — a gate refused one file (it contained something that looks
like a secret). The other 24 went in.

## 5. Where the database is

**One file.** Everything — documents, chunks, vectors, the full-text index — is inside it.

```
<root>/vrusha.db            the database (SQLite; 1.99 MB for 24 documents)
<root>/manifests/*.jsonl    one line per ingest: what came in, and what was refused
```

`<root>` defaults to `~/.vrusha` and is set with `--root` or `VRUSHA_ROOT`:

```bash
vrusha --root /tmp/demo ingest --dir ~/my-docs --licence MIT   # database at /tmp/demo/vrusha.db
```

**Back it up by copying the one file.** No server, no daemon, no Docker.

### What is inside it

```
documents    24     one row per file
chunks      273     one row per passage — the unit that is searched
vectors     273     one embedding per chunk
chunks_fts  273     SQLite's own full-text index (BM25)
sig_bands  4368     locality-sensitive bands for fast candidate lookup
edges         0     relations, extracted from prose (0 until you run `entities`)
```

Inspect it with any SQLite client:

```bash
sqlite3 ~/.vrusha/vrusha.db "SELECT COUNT(*) FROM chunks;"
```

## 6. Ask it something

```bash
vrusha query "how does the licence gate work"
```

```
  · vector via exact (failover: sqlite-vec did not answer; exact served the query)
  · bm25 60 candidates, vector 60 candidates
  [1] section  Harvesting, and what you may harvest
      file:///.../OPERATIONS.md
      fused=0.032 primary=0.032 bm25=7.578 vector=0.471
      The gates refuse, by name, sites whose terms forbid crawling or reuse…
```

`query` returns passages and their scores. `ask` adds an answer with citations:

```bash
vrusha ask "what is the address ranking speedup"
```

## 7. The other 34 commands

```bash
vrusha --help                     # every command, one line each
vrusha serve                      # a JSON API on http://127.0.0.1:8000
vrusha evaluate --set docs        # measure retrieval on the labelled set
vrusha verify                     # quality control over the store
vrusha report                     # one page about the store
```

## 8. If something goes wrong

| symptom | cause | fix |
|---|---|---|
| `ingest: error: --dir is required` | the flag is `--dir`, not a bare path | `vrusha ingest --dir ./docs --licence MIT` |
| `stored 0 documents` | no licence given, or the file is **under 5 words** | add `--licence MIT`; `ingest --dir` accepts short documents, `harvest` requires 120 words |
| `torch not installed` | optional | ignore it, unless you want `train`/`generate` |
| `model2vec=0` in a benchmark | the optional embedder is missing | `pip install model2vec` |
| a `.pdf` reads as empty | PyMuPDF is not installed | `pip install pymupdf` |

## 9. Run the tests

```bash
pip install pytest
python -m pytest tests/ -q           # 1038 tests, about 3 minutes
```

Some tests skip without optional extras. `pip install Pillow pymupdf model2vec` turns most
of them on; `torch` covers two more.

---

**Where to read next:** `docs/README.md` indexes every document in the repository.
