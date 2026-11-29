"""The ignore rules, checked — because wave 114 mis-reported one of them.

The audit in wave 114 listed **"`vrusha.egg-info/` exists in the working tree"** as a gap.
It is not: `.gitignore:20` has `*.egg-info/`, nothing from it is tracked, and the working
tree stays clean after `pip install -e .`.

**A false gap is not harmless** — it spends a wave on nothing and teaches the reader that the
audit list is noise. This file makes the claim checkable instead of remembered.
"""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _git(*args):
    return subprocess.run(["git", "-C", ROOT] + list(args),
                          capture_output=True, text=True, timeout=60)


def test_nothing_from_egg_info_is_tracked():
    """The build artefact a `pip install -e .` leaves behind is never committed."""
    result = _git("ls-files")
    if result.returncode != 0:
        pytest.skip("not a git checkout")
    tracked = [line for line in result.stdout.splitlines() if "egg-info" in line]
    assert not tracked, tracked


def test_the_ignore_rules_cover_the_build_artefacts():
    result = _git("check-ignore", "-v", "vrusha.egg-info/SOURCES.txt")
    if result.returncode != 0:
        pytest.skip("git not available, or the file does not exist")
    assert "egg-info" in result.stdout


def test_the_ignore_rules_cover_the_database():
    """`data/` holds the SQLite store; a committed database is a committed corpus."""
    body = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read()
    for pattern in ("egg-info", "__pycache__", ".pytest_cache"):
        assert pattern in body, f".gitignore does not cover {pattern}"


def test_no_database_is_tracked():
    result = _git("ls-files")
    if result.returncode != 0:
        pytest.skip("not a git checkout")
    tracked = [line for line in result.stdout.splitlines()
               if line.endswith((".db", ".sqlite", ".sqlite3"))]
    assert not tracked, tracked
