# The Drive folder — what it holds, and how to keep it current

**One folder: `vrusha-data`.** Everything for this project, refreshed on every change.

| file | what is in it |
|---|---|
| `1-database.zip` | **the working database** — 253 documents, 1,489 chunks, 1,489 vectors |
| `2-docs.zip` | 105 work logs · 58 benchmark reports · 30 design documents |
| `3-code.zip` | source, tests, benchmarks, tools, config, examples |
| `0-INDEX.md` | the cheat sheet: every number with its interval |

## Refresh it in one command

```bash
python tools/drive_export.py --build --with-database   # all three zips, database included
python tools/drive_export.py --check                   # exits 1 when any of the three is stale
```

**`--with-database` is opt-in**, because building a 5 MB database on every run is a refresh nobody
would run. Without it, the docs and code zips are rebuilt and the database is left alone.

**Then upload the three files to the folder, replacing the old ones.** The upload is manual because
this tool has no standing credential for the user's Drive; **the build and the staleness check are
not**.

## Why `--check` exists

**A folder that is meant to be current is worse than one that never claimed to be.** The README
claimed "249 tests" for sixty waves and nobody noticed, because nothing compared it to the suite.

`--check` compares each zip's mtime against the newest source file, so **an export that has fallen
behind says so** instead of looking authoritative.

## Why the database is in the folder and not in git

`.gitignore` line 2 is `data/`, and `git ls-files | grep .db` returns nothing.

**A committed database is a committed corpus:**

- it grows the repository by 10 MB on every re-ingest, forever, in history
- the licence of every stored document travels with the code
- two people ingesting different sources cannot merge

**So the database is built, not committed** — `vrusha ingest --dir <files> --licence MIT` — and the
folder carries the built one.

## The database build, and why it is opt-in

`--with-database` ingests the repository's own docs and corpora into `drive-export/vrusha-store`,
**vacuums the file** — a vacuumed database compresses to about half, which is the difference between
fitting an upload limit and not — and zips it.

**`--licence MIT` is passed explicitly**: the level-1 rule refuses `unknown` rather than guessing.

**The store is written under `drive-export/`, which is git-ignored**, so the database is **built, not
committed** — the same rule `.gitignore`'s `data/` enforces for the normal path.

## What the folder is not

| it is not | why |
|---|---|
| a git mirror | use the repository for history; this is the data |
| auto-updating | the upload is manual; `--check` says when it is due |
| the full corpus | 269 documents, not the web; `vrusha harvest` fetches more |
| a stable snapshot | it is rebuilt on every change, and `0-INDEX.md` names the commit |
