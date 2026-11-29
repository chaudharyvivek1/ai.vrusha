"""The README is the first thing anyone reads, and it went stale once.

Wave 117 found it claiming **"249 tests"** when the suite had **1048**, and listing
"no PDF ingestion" and "no vector index beyond a linear scan" among the things that were
not built — three features that had shipped. **A README that describes a smaller project
than exists is worse than no README**, because it is believed.

The fix is the same as `docs/README.md` in wave 89: **check the numbers against the thing
they describe.**
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _readme():
    return open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()


def _count_tests():
    total = 0
    for name in os.listdir(os.path.join(ROOT, "tests")):
        if name.endswith(".py"):
            with open(os.path.join(ROOT, "tests", name), encoding="utf-8") as handle:
                total += len(re.findall(r"^\s*def test_", handle.read(), re.M))
    return total


def test_the_test_count_is_honest():
    """`249 tests` survived 60 waves because nothing compared it to the suite."""
    claimed = re.search(r"\*\*(\d+) tests\*\*", _readme())
    assert claimed, "the README no longer states a test count"
    actual = _count_tests()
    difference = abs(int(claimed.group(1)) - actual)
    assert difference <= 60, (
        f"README says {claimed.group(1)} tests, the suite has {actual}")


def test_the_readme_does_not_deny_a_feature_that_shipped():
    body = _readme()
    for denied in ("No PDF ingestion", "no PDF ingestion",
                   "No vector index beyond a linear scan",
                   "no JS-rendered pages"):
        assert denied not in body, f"the README still says {denied!r}"


def test_the_readme_links_the_quickstart_and_the_index():
    body = _readme()
    assert "QUICKSTART.md" in body, "the run book is not linked from the README"
    assert "docs/README.md" in body, "the documentation index is not linked"


def test_the_readme_states_the_database_is_one_file():
    """The question a new user actually asks."""
    assert "one file" in _readme().lower() or "SQLite" in _readme()


def test_the_readme_names_what_is_not_built():
    body = _readme()
    assert "not built" in body.lower()
    assert "extractive" in body.lower(), "the answer mode is not described honestly"
