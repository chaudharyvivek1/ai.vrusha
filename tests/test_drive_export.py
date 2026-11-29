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


def test_the_database_build_is_off_unless_asked():
    """**A refresh that builds a 5 MB database every time is a refresh nobody runs.** It is opt-in:
    `--with-database`."""
    import inspect
    signature = inspect.signature(drive_export.build)
    assert signature.parameters["with_database"].default is False


def test_the_database_zip_is_checked_for_staleness():
    """`--check` must cover all three zips, or the one that matters most can go stale silently."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    assert '("1-database.zip", [])' in source


def test_the_database_is_written_under_the_ignored_export_directory():
    """**Built, not committed** -- the same rule `.gitignore`'s `data/` enforces."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    assert 'os.path.join(OUT, "vrusha-store")' in source
    assert "licence=\"MIT\"" in source or "licence='MIT'" in source


# ---------------------------------------------------------------------------
# wave 152: the numbered layout, because a flat zip tells a reader nothing
# ---------------------------------------------------------------------------


def test_the_database_package_uses_a_numbered_layout():
    """**A flat zip with a 10 MB file in it tells a reader nothing.** The folders are numbered in
    the order you need them: read me, database, schema, manifests, examples, guide."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    for folder in ("01-database", "02-schema", "03-manifests", "04-example-queries",
                   "05-how-to-use"):
        assert folder in source, folder


def test_the_package_carries_a_read_me_first():
    """The first file a reader sees must say what the thing is, not assume they know."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    assert "00-READ-ME-FIRST.txt" in source
    assert "THE FOLDERS, IN THE ORDER YOU NEED THEM" in source


def test_the_package_carries_runnable_queries():
    """An example query that does not run is worse than none."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    assert "queries.sql" in source
    assert "SELECT COUNT(*) FROM chunks" in source


def test_the_package_explains_why_the_database_is_not_in_git():
    """The question the user actually asked, answered where they will look."""
    source = open(os.path.join(ROOT, "tools", "drive_export.py"), encoding="utf-8").read()
    assert "committed database is a committed corpus" in source
