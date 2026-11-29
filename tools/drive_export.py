"""Build the three zips that live in the user's Drive folder.

**A folder that is meant to be current is worse than one that never claimed to be** -- the README
claimed "249 tests" for sixty waves and nobody noticed. So this has a `--check` mode that says
whether the export is stale, and a test that runs it.

    python tools/drive_export.py --build     # writes ./drive-export/*.zip
    python tools/drive_export.py --check     # exits 1 when the zips are older than the source
"""
from __future__ import annotations

import os
import pathlib
import sqlite3
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drive-export")

#: `(zip name, [paths relative to the repository root])`
PARTS = [
    ("2-docs.zip", ["docs"]),
    ("3-code.zip", ["vrusha", "tests", "bench", "tools", "config", "scripts", "examples",
                    "pyproject.toml", "requirements.txt", "README.md", "QUICKSTART.md",
                    "CHANGELOG.md", ".gitignore"]),
]


def _newest_source() -> float:
    newest = 0.0
    for base in ("vrusha", "docs", "tests", "bench", "tools", "examples"):
        folder = os.path.join(ROOT, base)
        for directory, _sub, files in os.walk(folder):
            for name in files:
                path = os.path.join(directory, name)
                try:
                    newest = max(newest, os.path.getmtime(path))
                except OSError:
                    pass
    return newest


def build_database() -> str:
    """Ingest the repository's own content into a fresh store and zip it.

    **This was a documented gap**: `--build` rebuilt the docs and code zips, and the database was
    "rebuilt separately (it needs an ingest run)". A refresh that needs two procedures is a refresh
    that gets half done.

    The store is written under `drive-export/`, which is git-ignored, so **the database is built,
    not committed** -- the same rule `.gitignore`'s `data/` enforces for the normal path.
    """
    import shutil
    import sqlite3

    from vrusha.config import DEFAULTS, ensure_dirs, resolve
    from vrusha.harvest.fetch import Document
    from vrusha.ingest import ingest_documents
    from vrusha.languages import load_registry
    from vrusha.rules import load_rules
    from vrusha.store.db import Store
    from vrusha.store.embed import get_embedder

    store_root = os.path.join(OUT, "vrusha-store")
    if os.path.isdir(store_root):
        shutil.rmtree(store_root)
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = store_root
    ensure_dirs(cfg)

    documents = []
    for sub in ("docs", "docs/work", "docs/benchmarks"):
        folder = os.path.join(ROOT, sub)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.endswith(".md"):
                documents.append(Document(url=f"{sub}/{name}", title=name, status=200,
                                          text=open(os.path.join(folder, name),
                                                    encoding="utf-8").read()))
    corpora = os.path.join(ROOT, "examples", "corpora")
    if os.path.isdir(corpora):
        for sub in sorted(os.listdir(corpora)):
            folder = os.path.join(corpora, sub)
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                if name.endswith((".txt", ".md")):
                    documents.append(Document(
                        url=f"examples/corpora/{sub}/{name}", title=name, status=200,
                        text=open(os.path.join(folder, name), encoding="utf-8").read()))

    store = Store(resolve(cfg, "db"))
    report = ingest_documents(documents, store, cfg, load_rules(), load_registry(),
                              get_embedder(cfg), licence="MIT", verbose=False)
    store.close()
    # a vacuumed file compresses to about half, which is the difference between fitting an upload
    # limit and not
    connection = sqlite3.connect(resolve(cfg, "db"))
    connection.execute("VACUUM")
    connection.close()

    # **a numbered layout, because a flat zip with a 10 MB file in it tells a reader nothing.**
    # The order is the order you need them: read me, database, schema, manifests, examples, guide.
    package = os.path.join(OUT, "vrusha-database")
    if os.path.isdir(package):
        shutil.rmtree(package)
    for folder in ("01-database", "02-schema", "03-manifests", "04-example-queries",
                   "05-how-to-use"):
        os.makedirs(os.path.join(package, folder), exist_ok=True)
    shutil.copy(resolve(cfg, "db"), os.path.join(package, "01-database", "vrusha.db"))
    _write_package_docs(package, report)

    target = os.path.join(OUT, "1-database.zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for directory, _sub, files in os.walk(package):
            for name in files:
                path = os.path.join(directory, name)
                archive.write(path, os.path.relpath(path, OUT))
    shutil.rmtree(package)
    shutil.rmtree(store_root)
    print(f"wrote {target} ({os.path.getsize(target) / 1e6:.2f} MB) — "
          f"{report.stored} documents, {report.chunks} chunks")
    return target


def _write_package_docs(package: str, report) -> None:
    """The five small files that make the database usable without reading the source.

    **Every one of them answers a question a reader actually asks**: what is this, what is in it,
    what do I type, and why is it not in git.
    """
    read_me = (
        "vrusha database — read this first\n"
        "=================================\n\n"
        "WHAT THIS IS\n"
        f"  A working SQLite database. {report.stored} documents, {report.chunks} passages.\n"
        "  One file. No server, no daemon, no Docker.\n\n"
        "THE FOLDERS, IN THE ORDER YOU NEED THEM\n"
        "  01-database/          the database itself — vrusha.db\n"
        "  02-schema/            every table's CREATE statement, with its row count\n"
        "  03-manifests/         one line per ingest: what came in, what was refused\n"
        "  04-example-queries/   ready-to-run SQL and CLI commands\n"
        "  05-how-to-use/        install, query, back up, rebuild\n\n"
        "START HERE\n"
        "  1. Read 05-how-to-use/QUICKSTART.txt — three commands.\n"
        "  2. Run one query from 04-example-queries/queries.sql to check it works.\n\n"
        "THE ONE THING TO KNOW\n"
        "  The vectors were made with whichever embedder was installed at build time.\n"
        "  Query with a different one and the scores are meaningless — the store\n"
        "  records which built it and refuses to mix two in one file.\n")
    pathlib.Path(package, "00-READ-ME-FIRST.txt").write_text(read_me)

    connection = sqlite3.connect(os.path.join(package, "01-database", "vrusha.db"))
    tables = [row[0] for row in connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name")]
    lines = ["-- vrusha database schema", ""]
    for table in tables:
        sql = connection.execute("SELECT sql FROM sqlite_master WHERE name=?",
                                 (table,)).fetchone()[0]
        count = connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        lines.append(f"-- {table}: {count} rows")
        lines.append(f"{sql};")
        lines.append("")
    connection.close()
    pathlib.Path(package, "02-schema", "SCHEMA.sql").write_text("\n".join(lines))

    pathlib.Path(package, "03-manifests", "WHAT-GOES-HERE.txt").write_text(
        "One .jsonl file per ingest run: what came in, what was refused, and why.\n\n"
        f"This build refused {report.rejected} of {report.documents} documents.\n"
        "Re-run an ingest with verbose output and the manifest appears here.\n")

    pathlib.Path(package, "04-example-queries", "queries.sql").write_text(
        "-- Ready-to-run queries. Open with:  sqlite3 vrusha.db\n\n"
        "-- 1. How big is the store?\n"
        "SELECT (SELECT COUNT(*) FROM documents) AS documents,\n"
        "       (SELECT COUNT(*) FROM chunks)    AS chunks,\n"
        "       (SELECT COUNT(*) FROM vectors)   AS vectors;\n\n"
        "-- 2. Which files are in it, biggest first?\n"
        "SELECT d.url, COUNT(c.chunk_id) AS passages\n"
        "FROM documents d JOIN chunks c ON c.doc_id = d.doc_id\n"
        "GROUP BY d.url ORDER BY passages DESC LIMIT 20;\n\n"
        "-- 3. Full-text search, with SQLite's own ranking (BM25).\n"
        "--    No embedder, no model — the baseline the vector index has to beat.\n"
        "SELECT c.chunk_id, c.text\n"
        "FROM chunks_fts f JOIN chunks c ON c.chunk_id = f.rowid\n"
        "WHERE chunks_fts MATCH 'licence'\n"
        "ORDER BY bm25(chunks_fts) LIMIT 5;\n\n"
        "-- 4. Which embedder built this file?\n"
        "SELECT key, value FROM meta;\n")

    pathlib.Path(package, "04-example-queries", "commands.txt").write_text(
        "The same database through the tool, not raw SQL.\n\n"
        "  vrusha --root <folder containing vrusha.db> query \"how does the licence gate work\"\n"
        "  vrusha --root <folder containing vrusha.db> ask \"what is the address ranking speedup\"\n"
        "  vrusha --root <folder containing vrusha.db> report\n")

    pathlib.Path(package, "05-how-to-use", "QUICKSTART.txt").write_text(
        "QUICKSTART — three commands\n"
        "===========================\n\n"
        "1. UNZIP\n"
        "     unzip 1-database.zip -d ~/vrusha-data\n\n"
        "2. QUERY\n"
        "     vrusha --root ~/vrusha-data/vrusha-database/01-database query \"...\"\n\n"
        "   Or with plain SQLite, no tool at all:\n"
        "     sqlite3 ~/vrusha-data/vrusha-database/01-database/vrusha.db \"SELECT COUNT(*) FROM chunks;\"\n\n"
        "3. BACK UP\n"
        "     cp vrusha.db vrusha-backup.db\n\n"
        "IF A QUERY RETURNS NOTHING\n"
        "  Check --root points at the folder that CONTAINS vrusha.db, which is\n"
        "  01-database/ — not at the file itself.\n")

    pathlib.Path(package, "05-how-to-use", "REBUILD.txt").write_text(
        "REBUILDING THIS DATABASE\n"
        "========================\n\n"
        "  vrusha --root ~/my-data ingest --dir ./docs --licence MIT\n\n"
        "  --licence is required: the level-1 rule refuses `unknown` rather than guessing.\n\n"
        "WHY IT IS BUILT AND NOT COMMITTED\n"
        "  A committed database is a committed corpus: it grows the repository by 10 MB on\n"
        "  every re-ingest, carries every stored document's licence into git history, and\n"
        "  makes two people's ingests unmergeable.\n")


def build(with_database: bool = False) -> int:
    os.makedirs(OUT, exist_ok=True)
    for name, paths in PARTS:
        target = os.path.join(OUT, name)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for relative in paths:
                full = os.path.join(ROOT, relative)
                if os.path.isfile(full):
                    archive.write(full, relative)
                    continue
                for directory, _sub, files in os.walk(full):
                    for filename in files:
                        if filename.endswith(".pyc"):
                            continue
                        path = os.path.join(directory, filename)
                        archive.write(path, os.path.relpath(path, ROOT))
        print(f"wrote {target} ({os.path.getsize(target) / 1e6:.2f} MB)")
    if with_database:
        build_database()
    else:
        print("The database is NOT in these zips: it is built, not committed. "
              "Pass --with-database to build it too. See docs/DRIVE-SYNC.md.")
    return 0


def check() -> int:
    """Exit 1 when an export is older than the source it was built from."""
    newest = _newest_source()
    stale = []
    for name, _paths in PARTS + [("1-database.zip", [])]:
        target = os.path.join(OUT, name)
        if not os.path.exists(target):
            stale.append(f"{name}: missing")
        elif os.path.getmtime(target) < newest:
            stale.append(f"{name}: older than the source")
    if stale:
        print("the Drive export is stale: run python tools/drive_export.py --build",
              file=sys.stderr)
        for line in stale:
            print("  " + line, file=sys.stderr)
        return 1
    print("the Drive export is current")
    return 0


def main(argv) -> int:
    if "--check" in argv:
        return check()
    return build(with_database="--with-database" in argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
