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


def build() -> int:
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
    print("The database is NOT in these zips: it is built, not committed. See docs/DRIVE-SYNC.md.")
    return 0


def check() -> int:
    """Exit 1 when an export is older than the source it was built from."""
    newest = _newest_source()
    stale = []
    for name, _paths in PARTS:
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
    return build()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
