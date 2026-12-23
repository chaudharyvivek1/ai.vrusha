"""The handoff renders by `created_at`, so a re-export does not reorder memory.

One failure this file exists to prevent, observed on 2026-12-23 (d9fb05f, the
09:00 hour, found by review-2026-12-23T10-51.md):

`db.notes()` and `db.metrics()` ordered by `id DESC`, and `import_snapshot`
re-inserts both tables without an id, so every export/import round trip renumbers
them. The newest measurement in the store, cycle 7's suite_pass_rate 0.995968 at
n=1488, moved from id 24 to id 1 and fell outside the eight-row window the handoff
renders — `grep -c 0.995968` in HANDOFF.md gave 0 after the export and 1 before it.
Nothing existing could see it: the table did not shrink (23 metrics in, 23 out) and
the manifest's sha256 verified, because the file was the file.

So the test is not "ids are preserved". It is "a row that did not change does not
move", checked through the rendered handoff, which is what a reader reads.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cycle, db, export  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


def _round_trip(conn, tmp_path):
    """Export the store, import it into a fresh one, and hand back the copy.

    This is the operation that renumbers `notes` and `metrics`, and it is what the
    builder does every hour.
    """
    out = str(tmp_path / "snap")
    export.snapshot(conn, out, allow_drop=True)
    fresh = db.init(str(tmp_path / "fresh.db"))
    export.import_snapshot(fresh, out)
    return fresh


def _titles(rows):
    return [row["title"] for row in rows]


def _names(rows):
    return [row["name"] for row in rows]


# -- the rendered position, which is the thing a reader sees -----------------

def test_a_round_trip_leaves_the_notes_in_the_same_order(conn, tmp_path):
    for index in range(3):
        db.add_note(conn, f"n{index}", f"note {index}", f"body {index}")
    before = _titles(db.notes(conn, limit=8))
    assert before == ["note 2", "note 1", "note 0"]

    after = _titles(db.notes(_round_trip(conn, tmp_path), limit=8))
    assert after == before, "an export renumbered the notes and reversed the handoff"


def test_a_round_trip_leaves_the_metrics_in_the_same_order(conn, tmp_path):
    for index in range(3):
        db.add_metric(conn, f"m{index}", float(index), "ratio", n=10)
    before = _names(db.metrics(conn, limit=8))
    assert before == ["m2", "m1", "m0"]

    after = _names(db.metrics(_round_trip(conn, tmp_path), limit=8))
    assert after == before, "an export renumbered the metrics and reversed the handoff"


def test_the_newest_metric_survives_the_window_after_a_round_trip(conn, tmp_path):
    """The exact d9fb05f shape: more rows than the window, newest written last."""
    for index in range(12):
        db.add_metric(conn, f"old-{index}", float(index), "ratio", n=10)
    db.add_metric(conn, "suite_pass_rate", 0.995968, "ratio", n=1488,
                  ci_low=0.9912, ci_high=0.9982)
    fresh = _round_trip(conn, tmp_path)

    assert "suite_pass_rate" in _names(db.metrics(fresh, limit=8)), (
        "the newest number fell out of the eight-row window after an export"
    )
    assert "suite_pass_rate" in cycle.render_handoff(cycle.handoff(fresh)), (
        "the handoff rendered a 'recent numbers' table without the newest number"
    )


def test_the_handoff_names_the_newest_note_after_a_round_trip(conn, tmp_path):
    for index in range(4):
        db.add_note(conn, f"n{index}", f"note {index}", f"body {index}")
    fresh = _round_trip(conn, tmp_path)
    rendered = cycle.render_handoff(cycle.handoff(fresh))

    assert "note 3" in rendered
    assert rendered.index("note 3") < rendered.index("note 0"), (
        "the newest note is rendered below the oldest"
    )


# -- the tie, which is why the order is not created_at alone -----------------

def test_notes_written_in_the_same_second_keep_the_newest_first(conn, tmp_path):
    """`created_at` is stored to the second, so ties are the common case."""
    stamp = db.utcnow()
    for index in range(3):
        conn.execute(
            "INSERT INTO notes (slug, title, body, created_at) VALUES (?, ?, ?, ?)",
            (f"n{index}", f"note {index}", f"body {index}", stamp),
        )
    assert _titles(db.notes(conn, limit=8)) == ["note 2", "note 1", "note 0"]

    fresh = _round_trip(conn, tmp_path)
    assert _titles(db.notes(fresh, limit=8)) == ["note 2", "note 1", "note 0"], (
        "a same-second tie was decided by a renumbered id"
    )


def test_a_named_metric_history_is_newest_first(conn, tmp_path):
    db.add_metric(conn, "suite_pass_rate", 0.9, "ratio", n=10)
    db.add_metric(conn, "suite_pass_rate", 0.99, "ratio", n=1488)
    fresh = _round_trip(conn, tmp_path)

    values = [row["value"] for row in db.metrics(fresh, name="suite_pass_rate", limit=8)]
    assert values == [0.99, 0.9]
