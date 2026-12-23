"""M0's acceptance test, in code: a fresh clone must be able to continue.

The milestone says the loop exists when `python -m brain status` reports a cycle
and a task survives a fresh clone. Both halves were proven once, by hand, in the
hour that restored cycle 1 — and a proof done by hand is a proof that expires the
next time someone edits `brain/export.py`.

So the hand check becomes four assertions here:

1. every file the committed snapshot hashes still hashes to that value, so a state
   file edited or truncated by hand is caught rather than imported;
2. the manifest's counts agree with the rows actually in those files, so a manifest
   that claims 5 tasks over a `tasks.json` holding 3 fails here and not silently
   at 03:00;
3. importing `brain/state` into an empty database reproduces every count in the
   manifest — the step the hourly prompt runs before it trusts anything;
4. a task that existed before the clone is claimable after it, and a task that was
   already done is not handed out again.

These tests read the repository's own snapshot, so they cannot go stale: every
export re-writes the files they check.
"""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, export, queue  # noqa: E402

STATE = os.path.join(ROOT, "brain", "state")

#: manifest key -> the JSON file it counts rows in, and the list it counts.
ROW_FILES = {
    "cycles": ("cycles.json", "cycles"),
    "tasks": ("tasks.json", "tasks"),
    "notes": ("notes.json", "notes"),
    "metrics": ("metrics.json", "metrics"),
    "events": ("events.json", "events"),
}


def _manifest():
    with open(os.path.join(STATE, "snapshot.json"), encoding="utf-8") as handle:
        return json.load(handle)


def _count(conn, name):
    """`db.count()` for soft-delete tables; a raw count for `events`.

    `events` has no `deleted_at` on purpose — history is not editable — so
    `db.count()` refuses it. Counting it with `db.count()` in a test would make the
    test itself the thing that has to bend.
    """
    if name == "events":
        return int(conn.execute("SELECT COUNT(*) AS n FROM events").fetchone()["n"])
    return db.count(conn, name)


def _rows(name):
    filename, key = ROW_FILES[name]
    with open(os.path.join(STATE, filename), encoding="utf-8") as handle:
        return json.load(handle)[key]


def test_the_committed_snapshot_still_hashes_to_its_manifest():
    """A state file that no longer matches its sha256 is a state file to distrust."""
    manifest = _manifest()
    assert manifest["sha256"], "the manifest must hash at least one file"
    for name, expected in manifest["sha256"].items():
        path = os.path.join(STATE, name)
        assert os.path.exists(path), f"{name} is in the manifest but not on disk"
        with open(path, "rb") as handle:
            actual = hashlib.sha256(handle.read()).hexdigest()
        assert actual == expected, f"{name} changed after the snapshot was written"


def test_the_manifest_counts_agree_with_the_rows_in_its_files():
    """A count is a claim about a file; this is the check that makes it true."""
    manifest = _manifest()
    for name, (_, _) in ROW_FILES.items():
        assert manifest["counts"][name] == len(_rows(name)), (
            f"manifest says {manifest['counts'][name]} {name}, "
            f"the file holds {len(_rows(name))}"
        )


def test_a_fresh_clone_imports_the_committed_snapshot_exactly(tmp_path):
    """Step one of every hour: import, then compare against the manifest."""
    manifest = _manifest()
    fresh = db.init(str(tmp_path / "fresh-clone.db"))
    try:
        export.import_snapshot(fresh, STATE)
        for name in ROW_FILES:
            assert _count(fresh, name) == manifest["counts"][name], (
                f"{name} imported short: {_count(fresh, name)} of "
                f"{manifest['counts'][name]}"
            )
        assert db.count(fresh, "blobs") == manifest["counts"]["blobs"]
        assert db.count(fresh, "addresses") == manifest["counts"]["addresses"]
    finally:
        fresh.close()


def test_status_reports_a_cycle_on_a_fresh_clone(tmp_path, capsys):
    """`python -m brain status` must name the last cycle after a clone, not 0."""
    manifest = _manifest()
    assert manifest["counts"]["cycles"] >= 1, "there is no cycle to report"
    target = str(tmp_path / "status.db")

    assert cli.main(["--db", target, "import", "--dir", STATE]) == 0
    assert cli.main(["--db", target, "status"]) == 0

    out = capsys.readouterr().out
    conn = db.connect(target)
    try:
        last = db.summary(conn)["cycle_no"]
    finally:
        conn.close()
    assert last == manifest["counts"]["cycles"]
    assert "cycle" in out.lower()
    assert str(last) in out


def test_a_task_survives_a_fresh_clone_and_is_still_claimable(tmp_path):
    """The queue is the half of the state the next hour acts on."""
    source = db.init(str(tmp_path / "source.db"))
    snap = str(tmp_path / "snap")
    try:
        with cycle.run(source, "hour-01", summary="an hour that leaves work behind"):
            queue.add_task(source, "task-open", "Still to do", priority=90)
            queue.add_task(source, "task-later", "Do this after", priority=40)
            finished = queue.claim(source, "hour-01")
            queue.complete(source, finished["slug"], "done in hour one", "done")
        export.snapshot(source, snap)
    finally:
        source.close()

    fresh = db.init(str(tmp_path / "clone.db"))
    try:
        export.import_snapshot(fresh, snap)

        # The finished task came back finished, and is not offered again.
        assert queue.get(fresh, "task-open")["state"] == "done"
        offered = queue.next_pending(fresh)
        assert offered is not None and offered["slug"] == "task-later"

        claimed = queue.claim(fresh, "hour-02")
        assert claimed["slug"] == "task-later"
        assert claimed["owner"] == "hour-02"
        assert claimed["attempts"] == 1
        assert queue.stats(fresh)["done"] == 1
    finally:
        fresh.close()


def test_the_goal_survives_a_fresh_clone(tmp_path):
    """A clone with tasks but no goal is a queue with no reason to be worked."""
    source = db.init(str(tmp_path / "goal-source.db"))
    snap = str(tmp_path / "goal-snap")
    try:
        db.set_meta(source, "goal", "compose answers from retrieved passages")
        export.snapshot(source, snap)
    finally:
        source.close()

    fresh = db.init(str(tmp_path / "goal-clone.db"))
    try:
        export.import_snapshot(fresh, snap)
        assert db.get_meta(fresh, "goal") == "compose answers from retrieved passages"
    finally:
        fresh.close()
