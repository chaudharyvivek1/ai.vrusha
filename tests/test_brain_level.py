"""A task's level is validated where it is written, not where it is read.

The defect this closes was found by review-2026-12-23T11-46 (F1) and reproduced in
cycle 10: `brain/state/tasks.json` held **6 of 44 rows** whose level was not one of
L1..L4 — `2` once, `3` twice, `m0` three times. `brain/cli.py` passed `--level`
through verbatim and `queue.add_task` stored it as an unvalidated string, and
nothing read the field, so no test could catch it. A field with no validator and no
reader does not stay wrong in one row; it stays wrong quietly.

Two decisions are pinned here because they are the ones a later hand could undo:

**A bare digit is normalised, not refused.** `--level 2` is a caller who meant `L2`
and did not type the letter; refusing it would turn a typo into an error for no gain.

**Everything else is refused, naming the value.** `m0` is a slug prefix that landed
in the level slot, and no rule maps it to a real level — the three rows holding it
have to be repaired by reading each task's spec, which is a judgement, not a
normalisation. So the writer refuses rather than guesses.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, db, queue  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


def test_every_level_in_the_set_is_accepted(conn):
    for i, level in enumerate(queue.LEVELS):
        task = queue.add_task(conn, f"t{i}", "T", "spec", level=level)
        assert task["level"] == level


def test_a_bare_digit_is_normalised_to_the_lettered_level(conn):
    task = queue.add_task(conn, "t", "T", "spec", level="2")
    assert task["level"] == "L2"
    assert queue.get(conn, "t")["level"] == "L2"


def test_a_bare_digit_survives_the_export_and_the_reimport(conn, tmp_path):
    from brain import export

    queue.add_task(conn, "t", "T", "spec", level="3")
    out = str(tmp_path / "state")
    export.snapshot(conn, out)
    fresh = db.init(str(tmp_path / "fresh.db"))
    try:
        export.restore(fresh, out)
        assert queue.get(fresh, "t")["level"] == "L3"
    finally:
        fresh.close()


def test_a_slug_prefix_in_the_level_slot_is_refused_and_names_the_value(conn):
    with pytest.raises(ValueError) as refused:
        queue.add_task(conn, "t", "T", "spec", level="m0")
    assert "m0" in str(refused.value)
    assert queue.get(conn, "t") is None


def test_an_unknown_lettered_level_is_refused(conn):
    with pytest.raises(ValueError) as refused:
        queue.add_task(conn, "t", "T", "spec", level="L5")
    assert "L5" in str(refused.value)
    assert queue.get(conn, "t") is None


def test_an_empty_level_is_refused(conn):
    with pytest.raises(ValueError):
        queue.add_task(conn, "t", "T", "spec", level="   ")
    assert queue.get(conn, "t") is None


def test_the_normaliser_does_not_strip_a_meaningful_letter(tmp_path):
    assert queue.normalise_level(" L1 ") == "L1"
    assert queue.normalise_level("4") == "L4"
    with pytest.raises(ValueError):
        queue.normalise_level("l2")


def test_the_cli_normalises_a_bare_digit(tmp_path):
    path = str(tmp_path / "brain.db")
    assert cli.main(["--db", path, "task", "add", "--slug", "t",
                     "--title", "T", "--level", "2"]) == 0
    conn = db.init(path)
    try:
        assert queue.get(conn, "t")["level"] == "L2"
    finally:
        conn.close()


def test_the_cli_refuses_a_slug_prefix_as_a_level(tmp_path):
    path = str(tmp_path / "brain.db")
    with pytest.raises(ValueError) as refused:
        cli.main(["--db", path, "task", "add", "--slug", "t",
                  "--title", "T", "--level", "m0"])
    assert "m0" in str(refused.value)
    conn = db.init(path)
    try:
        assert queue.get(conn, "t") is None
    finally:
        conn.close()
