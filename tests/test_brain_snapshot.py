"""The snapshot both ways — because a snapshot you cannot read back is a lie.

The first version of `brain/export.py` could only write. The first scheduled hour
after it ran on an empty database and lost the cycle history: `cycle_no` went from
1 to 0 and three journal entries became one. Nothing raised, because "write a
snapshot" and "read a snapshot" are two promises and only one was kept.

These tests exist so that failure cannot come back quietly.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, export, queue  # noqa: E402


@pytest.fixture()
def filled(tmp_path):
    """A store with history in every table: cycles, events, tasks, notes, metrics."""
    path = str(tmp_path / "source.db")
    conn = db.init(path)
    db.set_meta(conn, "goal", "train a CPU-only model")

    with cycle.run(conn, "hour-01", summary="first hour"):
        db.add_note(conn, "n1", "First note", "body one", 1)
        queue.add_task(conn, "task-a", "Task A")
        queue.add_task(conn, "task-b", "Task B", priority=90)
        claimed = queue.claim(conn, "hour-01")
        queue.complete(conn, claimed["slug"], "done in hour one", "done")
        db.add_metric(conn, "answer", 0.149, n=1259, ci_low=0.13, ci_high=0.17)

    with cycle.run(conn, "hour-02", summary="second hour"):
        db.add_note(conn, "n2", "Second note", "body two", 2)

    yield conn, str(tmp_path / "snap"), str(tmp_path / "fresh.db")
    conn.close()


def test_a_snapshot_round_trips_into_an_empty_store(filled):
    conn, snap, fresh_path = filled
    before = db.summary(conn)
    export.snapshot(conn, snap)

    fresh = db.init(fresh_path)
    added = export.import_snapshot(fresh, snap)
    after = db.summary(fresh)

    assert added["cycles"] == 2
    assert added["tasks"] == 2
    assert added["notes"] == 2
    assert added["metrics"] == 1
    assert after["cycle_no"] == before["cycle_no"] == 2
    assert after["goal"] == before["goal"]
    assert after["tasks_done"] == before["tasks_done"]
    assert queue.stats(fresh) == queue.stats(conn)
    fresh.close()


def test_the_journal_survives_the_round_trip(filled):
    """The exact loss the first scheduled hour suffered: 3 events became 1."""
    conn, snap, fresh_path = filled
    export.snapshot(conn, snap)
    original = [dict(row) for row in db.events(conn, limit=1000)]

    fresh = db.init(fresh_path)
    export.import_snapshot(fresh, snap)
    restored = [dict(row) for row in db.events(fresh, limit=1000)]

    assert len(restored) == len(original)
    assert [(r["kind"], r["subject"], r["cycle_no"]) for r in restored] == \
           [(r["kind"], r["subject"], r["cycle_no"]) for r in original]
    fresh.close()


def test_importing_twice_adds_nothing(filled):
    conn, snap, fresh_path = filled
    export.snapshot(conn, snap)
    fresh = db.init(fresh_path)

    first = export.import_snapshot(fresh, snap)
    second = export.import_snapshot(fresh, snap)

    assert sum(first.values()) > 0
    assert sum(second.values()) == 0, second
    assert db.count(fresh, "notes") == 2
    fresh.close()


def test_importing_an_old_snapshot_cannot_remove_newer_rows(filled):
    """Additive, not authoritative: an old snapshot may not delete the present."""
    conn, snap, fresh_path = filled
    export.snapshot(conn, snap)

    fresh = db.init(fresh_path)
    export.import_snapshot(fresh, snap)
    db.add_note(fresh, "n3", "Written after the snapshot", "newer than the file")

    export.import_snapshot(fresh, snap)  # the same, older, file again
    assert db.count(fresh, "notes") == 3
    fresh.close()


def test_the_snapshot_is_not_truncated(filled):
    """No LIMIT: 600 more events must all export, not the first 500."""
    conn, snap, _ = filled
    base = len(db.events(conn, limit=100000))
    for index in range(600):
        db.add_event(conn, "finding", f"subject-{index}", {"i": index})
    export.snapshot(conn, snap)

    events = json.load(open(os.path.join(snap, "events.json"), encoding="utf-8"))["events"]
    assert len(events) == base + 600
    manifest = json.load(open(os.path.join(snap, "snapshot.json"), encoding="utf-8"))
    assert manifest["counts"]["events"] == len(events)


def test_the_manifest_hashes_every_file_it_wrote(filled):
    conn, snap, _ = filled
    export.snapshot(conn, snap)
    manifest = json.load(open(os.path.join(snap, "snapshot.json"), encoding="utf-8"))
    for name in ("state.json", "tasks.json", "notes.json", "metrics.json",
                 "cycles.json", "events.json"):
        assert name in manifest["sha256"]
        assert len(manifest["sha256"][name]) == 64


def test_restore_reads_several_snapshots_oldest_first(filled, tmp_path):
    conn, snap, fresh_path = filled
    export.snapshot(conn, snap)
    fresh = db.init(fresh_path)

    total = export.restore(fresh, snap, snap)
    assert total["cycles"] == 2      # counted once, not twice
    assert db.count(fresh, "notes") == 2
    fresh.close()


def test_a_snapshot_that_is_missing_files_is_not_an_error(tmp_path):
    """A brand-new hour may find only some of the files. That is not a failure."""
    empty = tmp_path / "partial"
    empty.mkdir()
    (empty / "state.json").write_text('{"goal": "only the goal"}', encoding="utf-8")

    conn = db.init(str(tmp_path / "p.db"))
    added = export.import_snapshot(conn, str(empty))
    assert added["meta"] == 1
    assert db.get_meta(conn, "goal") == "only the goal"
    conn.close()


def test_the_cli_opens_and_closes_a_cycle(tmp_path):
    path = str(tmp_path / "cli.db")
    assert cli.main(["--db", path, "cycle", "begin", "--agent", "hour-01"]) == 0
    assert cli.main(["--db", path, "cycle", "end", "--cycle-no", "1",
                     "--summary", "did the thing"]) == 0
    conn = db.connect(path)
    assert cycle.current(conn)["status"] == "done"
    assert cycle.current(conn)["summary"] == "did the thing"
    conn.close()


def test_the_cli_imports_a_snapshot(filled, tmp_path):
    conn, snap, _ = filled
    export.snapshot(conn, snap)
    target = str(tmp_path / "cli-fresh.db")

    assert cli.main(["--db", target, "import", "--dir", snap]) == 0
    restored = db.connect(target)
    assert db.count(restored, "notes") == 2
    assert cycle.current(restored)["cycle_no"] == 2
    restored.close()


def test_an_hour_can_be_run_entirely_from_the_shell(filled, tmp_path):
    """The whole loop, no Python: import, open, claim, close, export."""
    conn, snap, _ = filled
    export.snapshot(conn, snap)
    target = str(tmp_path / "shell.db")

    assert cli.main(["--db", target, "import", "--dir", snap]) == 0
    assert cli.main(["--db", target, "cycle", "begin", "--agent", "hour-03"]) == 0
    assert cli.main(["--db", target, "claim", "--agent", "hour-03"]) == 0
    assert cli.main(["--db", target, "cycle", "end", "--cycle-no", "3",
                     "--summary", "shell hour"]) == 0

    check = db.connect(target)
    assert cycle.current(check)["cycle_no"] == 3
    assert cycle.current(check)["agent"] == "hour-03"
    assert queue.stats(check)["active"] == 1
    check.close()
