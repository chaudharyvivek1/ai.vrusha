"""The ledger, and the two things that would make it lie.

`docs/BENCHMARK-LEDGER.md` is generated from `tools/data/ledger.py`. Two failure modes:

1. **It goes stale** -- a change lands and the ledger does not. Guarded by `--check`.
2. **It claims a wave that has no work log** -- the ledger would then describe work nobody can
   read. Guarded by checking every wave has a file in `docs/work/`.
"""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from ledger_data import ROWS  # noqa: E402


def _log_text():
    folder = os.path.join(ROOT, "docs", "work")
    return "\n".join(open(os.path.join(folder, name), encoding="utf-8").read()
                     for name in os.listdir(folder) if name.endswith(".md"))


def test_the_ledger_is_current():
    result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "bench_ledger.py"),
                             "--check"], capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr


def test_every_row_has_a_direction():
    for row in ROWS:
        assert row.direction in ("UP", "DOWN", "FLAT", "NEW", "NONE"), row


def test_every_change_has_a_work_log():
    """A ledger row for a change nobody wrote up is a claim without a source."""
    logs = _log_text()
    missing = [row.wave for row in ROWS
               if str(row.wave) not in logs]
    assert not missing, f"waves with no work log: {missing}"


def test_a_down_row_explains_itself():
    """The one row that made things worse is the most useful in the file -- it must say why."""
    for row in ROWS:
        if row.direction == "DOWN":
            assert len(row.note) > 20, row


def test_the_directions_are_not_all_one_value():
    """A ledger where everything went up is not a ledger."""
    kinds = {row.direction for row in ROWS}
    assert len(kinds) >= 4, kinds


def test_the_ledger_states_its_own_limits():
    body = open(os.path.join(ROOT, "docs", "BENCHMARK-LEDGER.md"), encoding="utf-8").read()
    assert "The limits of this ledger" in body
    assert "does **not** mean" in body


def test_the_significance_table_is_honest():
    """Seven `UP` rows, and the file must say only two are statistically significant."""
    body = open(os.path.join(ROOT, "docs", "BENCHMARK-LEDGER.md"), encoding="utf-8").read()
    assert "Only two of the seven are statistically significant" in body


def test_the_ledger_data_is_not_in_an_ignored_directory():
    """**The bug CI caught.** `.gitignore` has `data/` for the SQLite store, and the ledger data
    lived in `tools/data/` -- so it was **never committed**, and CI failed with
    `ModuleNotFoundError: No module named 'data'` while the local run passed.

    **A pattern written for one directory silently excluded a source file.** This test checks the
    path is not ignored, so it cannot happen again under a different name.
    """
    import subprocess as _subprocess

    path = os.path.join(ROOT, "tools", "ledger_data.py")
    assert os.path.exists(path)
    result = _subprocess.run(["git", "-C", ROOT, "check-ignore", "-v", path],
                             capture_output=True, text=True, timeout=60)
    if result.returncode not in (0, 1):
        pytest.skip("git is not available")
    assert result.returncode == 1, f"the ledger data is git-ignored: {result.stdout}"


def test_every_tracked_source_file_is_reachable():
    """The same class of bug, generally: a file the code imports must be tracked by git."""
    import subprocess as _subprocess

    for name in ("tools/ledger_data.py", "tools/bench_ledger.py", "tools/docs_index.py"):
        result = _subprocess.run(["git", "-C", ROOT, "ls-files", "--error-unmatch", name],
                                 capture_output=True, text=True, timeout=60)
        if result.returncode not in (0, 128):
            pytest.skip("not a git checkout")
        assert result.returncode == 0, f"{name} is not tracked"
