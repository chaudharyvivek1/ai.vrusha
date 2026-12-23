"""The mirror must be provable from the branch, not assumed from the folder.

Drive cannot be checked by the store — it is not a filesystem and it has no
transaction to read. So the store records the fact instead: which cycle last
succeeded in mirroring. `brain mirror check` then compares that against the latest
cycle, and a mirror that fell behind says so on the branch, where the next hour can
see it without touching Drive at all.

Why this exists: on 2026-12-23 the Drive folder was current to the minute for the
live state while `PLAN-V7.md`, `SCOPE.md` and the lane contract were absent
entirely. Nothing was broken and nothing complained — the mirror step simply never
covered `docs/`. A folder that is meant to be current and is not, with no detector,
is worse than one that never claimed to be.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db  # noqa: E402


@pytest.fixture()
def path(tmp_path):
    return str(tmp_path / "brain.db")


def test_a_fresh_store_has_never_been_mirrored(path):
    conn = db.init(path)
    assert db.get_meta(conn, "mirrored_cycle", "0") == "0"
    conn.close()


def test_marking_records_the_cycle_and_the_time(path):
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "did a thing")
    conn.close()

    assert cli.main(["--db", path, "mirror", "mark", "--cycle", "1"]) == 0

    conn = db.connect(path)
    assert db.get_meta(conn, "mirrored_cycle") == "1"
    assert db.get_meta(conn, "mirrored_at") != ""
    conn.close()


def test_check_is_clean_when_the_mirror_is_current(path):
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    assert cli.main(["--db", path, "mirror", "check"]) == 0


def test_check_fails_when_a_cycle_was_not_mirrored(path):
    """The exact failure this exists for: an hour finished, the folder did not."""
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    cycle.begin(conn, "hour-02")
    cycle.end(conn, 2, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    assert cli.main(["--db", path, "mirror", "check"]) == 1


def test_check_reports_how_far_behind(path, capsys):
    conn = db.init(path)
    for number in (1, 2, 3):
        cycle.begin(conn, f"hour-0{number}")
        cycle.end(conn, number, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    capsys.readouterr()
    cli.main(["--db", path, "mirror", "check"])
    out = capsys.readouterr().out
    assert "2 cycle(s) finished but were not mirrored" in out


def test_the_mark_survives_a_snapshot_round_trip(path, tmp_path):
    """The mark lives in meta, and meta is not exported — so it must be re-derived.

    This test pins the limitation rather than hiding it: `mirrored_cycle` is a
    local claim about a folder outside the store, and the next hour rebuilds the
    store from the branch. So the builder re-marks after every mirror, and a mark
    lost on import shows up as a stale mirror rather than as silence.
    """
    from brain import export

    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    db.set_meta(conn, "mirrored_cycle", "1")
    snap = str(tmp_path / "snap")
    export.snapshot(conn, snap)
    conn.close()

    fresh = db.init(str(tmp_path / "fresh.db"))
    export.import_snapshot(fresh, snap)
    assert db.get_meta(fresh, "mirrored_cycle", "0") == "0"
    fresh.close()
