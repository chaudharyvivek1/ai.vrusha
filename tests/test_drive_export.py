"""The Drive export, and the two ways a "current" folder lies.

1. **It goes stale** -- a change lands and the zips do not. Guarded by `--check`.
2. **It includes the database**, which would defeat the reason the database is not in git.

Plus: `drive-export/` must be ignored, or the zips land in the repository and the whole exercise
is circular.
"""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import drive_export  # noqa: E402


def test_the_parts_do_not_include_the_database():
    """**The database is built, not committed.** An export that carried it would put a corpus in
    the repository through the back door."""
    for _name, paths in drive_export.PARTS:
        for path in paths:
            assert "data" not in path.split("/")
            assert not path.endswith(".db")


def test_the_build_covers_docs_and_code():
    names = [name for name, _paths in drive_export.PARTS]
    assert "2-docs.zip" in names
    assert "3-code.zip" in names


def test_the_check_reports_missing_exports(tmp_path, monkeypatch):
    """A missing zip is stale, not "fine"."""
    monkeypatch.setattr(drive_export, "OUT", str(tmp_path / "nothing"))
    assert drive_export.check() == 1


def test_the_export_directory_is_git_ignored():
    """Otherwise the zips are committed and the folder is redundant."""
    result = subprocess.run(["git", "-C", ROOT, "check-ignore", "drive-export/2-docs.zip"],
                            capture_output=True, text=True, timeout=60)
    if result.returncode not in (0, 1):
        pytest.skip("not a git checkout")
    assert result.returncode == 0, "drive-export/ is not ignored"


def test_the_sync_document_exists_and_says_how_to_refresh():
    body = open(os.path.join(ROOT, "docs", "DRIVE-SYNC.md"), encoding="utf-8").read()
    assert "drive_export.py --build" in body
    assert "drive_export.py --check" in body
    assert "built, not committed" in body
