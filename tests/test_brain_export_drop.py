"""An export that shrinks a table must be visible before it is written.

On 2026-12-23 a `brain export` rewrote `cycles.json` from 1 row to 0 and
`events.json` from 3 rows to 1, and the commit message did not mention it
(review-2026-12-23T05-49). Nothing raised: writing a snapshot over a directory
that already held a fuller one is not an error to SQLite, and the manifest
happily hashed the shorter files.

That is the worst shape a data-loss bug can have here, because the snapshot is
what the next hour imports. A snapshot that is short imports cleanly and the
hour builds on it.

So the guard is a count, taken before a byte is written: for every table, how
many rows does the directory already hold, and how many does this store have.
Fewer is a refusal with a per-table delta, and `--allow-drop` is the only way to
say the loss is intended.

The one case that must keep working is soft delete. `brain/db.py` never removes a
row, it marks it, and the snapshot omits the marked row. A guard that counted
only live rows would therefore refuse an hour's own legitimate export the moment
that hour soft-deleted anything. Counting the physical row - the marked one
included - is what makes the two cases distinguishable: a soft delete leaves the
count alone, a store that came up short does not.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, export, queue  # noqa: E402


def _store(path, cycles):
    """A store with `cycles` closed cycles, so cycles.json has that many rows."""
    conn = db.init(path)
    for n in range(1, cycles + 1):
        with cycle.run(conn, f"hour-{n:02d}", summary=f"hour {n}"):
            db.add_note(conn, f"n{n}", f"Note {n}", f"body {n}", n)
    return conn


@pytest.fixture()
def three_then_two(tmp_path):
    """A directory holding a 3-cycle snapshot, and a separate 2-cycle store."""
    target = str(tmp_path / "state")
    big = _store(str(tmp_path / "big.db"), 3)
    export.snapshot(big, target)
    big.close()

    small = _store(str(tmp_path / "small.db"), 2)
    yield small, str(tmp_path / "small.db"), target
    small.close()


def _rows(path, key):
    with open(path, encoding="utf-8") as handle:
        return len(json.load(handle)[key])


def test_the_guard_sees_the_shrink_before_writing(three_then_two):
    conn, _, target = three_then_two
    drops = export.shrinking_tables(conn, target)
    assert drops["cycles"] == {"snapshot": 3, "store": 2}
    assert "notes" in drops, "the notes table shrank too: 3 rows on disk, 2 in the store"


def test_an_export_that_would_shrink_a_table_is_refused(three_then_two, capsys):
    conn, path, target = three_then_two
    cycles_file = os.path.join(target, "cycles.json")
    before = open(cycles_file, "rb").read()

    code = cli.main(["--db", path, "export", "--dir", target])

    assert code == 5
    assert open(cycles_file, "rb").read() == before, "a refused export must write nothing"
    out = capsys.readouterr()
    assert "cycles" in out.err and "3 -> 2" in out.err
    assert "pass --allow-drop" in out.out


def test_allow_drop_writes_and_names_the_table_and_both_counts(three_then_two, capsys):
    conn, path, target = three_then_two

    code = cli.main(["--db", path, "export", "--dir", target, "--allow-drop"])

    assert code == 0
    assert _rows(os.path.join(target, "cycles.json"), "cycles") == 2
    err = capsys.readouterr().err
    assert "cycles: 3 -> 2" in err


def test_a_soft_deleted_row_still_counts_as_a_row(tmp_path):
    """The case a naive count breaks: the hour soft-deletes, then exports."""
    target = str(tmp_path / "state")
    conn = _store(str(tmp_path / "source.db"), 3)
    export.snapshot(conn, target)

    assert db.soft_delete(conn, "cycles", "cycle_no = ?", (3,)) == 1

    assert export.shrinking_tables(conn, target) == {}, (
        "a soft delete is not a loss; the physical row is still there"
    )
    assert cli.main(["--db", str(tmp_path / "source.db"), "export", "--dir", target]) == 0
    # The written snapshot omits the marked row, which is the existing behaviour.
    assert _rows(os.path.join(target, "cycles.json"), "cycles") == 2
    conn.close()


def test_a_store_that_caught_up_is_not_refused(three_then_two):
    """The guard is a comparison, not a lock: growth always writes."""
    conn, _, target = three_then_two
    with cycle.run(conn, "hour-03", summary="third hour"):
        db.add_note(conn, "n3", "Note 3", "body 3", 3)
    assert export.shrinking_tables(conn, target) == {}


def test_an_empty_directory_is_never_a_shrink(tmp_path):
    conn = _store(str(tmp_path / "source.db"), 1)
    target = str(tmp_path / "fresh")
    assert export.shrinking_tables(conn, target) == {}
    assert export.snapshot(conn, target)["snapshot.json"].endswith("snapshot.json")
    conn.close()


def test_the_library_call_refuses_too(tmp_path):
    """A caller that is not the CLI gets the same protection."""
    target = str(tmp_path / "state")
    big = _store(str(tmp_path / "big.db"), 3)
    export.snapshot(big, target)
    big.close()

    small = _store(str(tmp_path / "small.db"), 2)
    with pytest.raises(export.SnapshotShrinks) as caught:
        export.snapshot(small, target)
    assert "cycles" in str(caught.value)
    assert caught.value.drops["cycles"] == {"snapshot": 3, "store": 2}
    # And the override is explicit, never silent.
    export.snapshot(small, target, allow_drop=True)
    assert _rows(os.path.join(target, "cycles.json"), "cycles") == 2
    small.close()


def test_the_module_main_exits_five(three_then_two, capsys):
    conn, path, target = three_then_two
    assert export.main(["--db", path, "--dir", target]) == 5
    assert "cycles" in capsys.readouterr().err
