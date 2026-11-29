"""Build the three zips that live in the user's Drive folder.

**A folder that is meant to be current is worse than one that never claimed to be** -- the README
claimed "249 tests" for sixty waves and nobody noticed. So this has a `--check` mode that says
whether the export is stale, and a test that runs it.

    python tools/drive_export.py --build     # writes ./drive-export/*.zip
    python tools/drive_export.py --check     # exits 1 when the zips are older than the source
"""
from __future__ import annotations

import os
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

    target = os.path.join(OUT, "1-database.zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for directory, _sub, files in os.walk(store_root):
            for name in files:
                path = os.path.join(directory, name)
                archive.write(path, os.path.relpath(path, OUT))
    shutil.rmtree(store_root)
    print(f"wrote {target} ({os.path.getsize(target) / 1e6:.2f} MB) — "
          f"{report.stored} documents, {report.chunks} chunks")
    return target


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
