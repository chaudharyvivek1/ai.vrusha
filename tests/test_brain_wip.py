"""The bounded working set, the blocked-decision, and the register that survives.

Three failures this file exists to prevent, all of them observed on 2026-12-23:

1. The queue diverged — readers added ~2.3 tasks an hour, the builder closed 1.0,
   so the backlog grew by ~31 a day and the milestone work was never reached.
2. `blocked` was a graveyard: a task parked there was never looked at again.
3. The dead-end register was written to a gitignored database and never exported,
   so every escalation died with the sandbox and the next hour repeated the wall.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, export, queue  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


# -- the bounded working set ------------------------------------------------

def test_a_task_lands_in_pending_while_there_is_room(conn):
    task = queue.add_task(conn, "one", "One")
    assert task["state"] == "pending"


def test_a_task_past_the_cap_lands_in_the_backlog(conn):
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}")
    over = queue.add_task(conn, "over", "One too many")

    assert over["state"] == "backlog"
    assert queue.open_count(conn) == queue.WIP_CAP
    assert queue.stats(conn)["backlog"] == 1


def test_the_backlog_is_not_claimable(conn):
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}")
    queue.add_task(conn, "over", "One too many")

    claimed = {queue.claim(conn, "hour")["slug"] for _ in range(queue.WIP_CAP)}
    assert "over" not in claimed
    assert queue.claim(conn, "hour") is None


def test_promote_fills_the_working_set_in_priority_order(conn):
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}", priority=10)
    queue.add_task(conn, "low", "Low", priority=20)
    queue.add_task(conn, "high", "High", priority=99)

    queue.complete(conn, "t0", "", "done")          # one slot frees
    promoted = queue.promote(conn)

    assert promoted == ["high"]
    assert queue.get(conn, "high")["state"] == "pending"
    assert queue.get(conn, "low")["state"] == "backlog"


def test_promote_does_nothing_when_the_set_is_full(conn):
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}")
    queue.add_task(conn, "over", "Over")
    assert queue.promote(conn) == []
    assert queue.get(conn, "over")["state"] == "backlog"


def test_opening_a_cycle_promotes_from_the_backlog(conn):
    """Without this the backlog is a second queue nobody drains."""
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}", priority=10)
    queue.add_task(conn, "waiting", "Waiting", priority=90)
    queue.complete(conn, "t0", "", "done")

    cycle.begin(conn, "hour-01")

    assert queue.get(conn, "waiting")["state"] == "pending"
    begins = [dict(row) for row in db.events(conn) if row["subject"] == "cycle-1"]
    assert json.loads(begins[0]["body"])["promoted"] == ["waiting"]


def test_the_backlog_is_visible_in_the_handoff(conn):
    for index in range(queue.WIP_CAP):
        queue.add_task(conn, f"t{index}", f"Task {index}")
    queue.add_task(conn, "over", "One too many")

    bundle = cycle.handoff(conn)
    assert bundle["backlog"] == 1
    assert "backlog" in cycle.render_handoff(bundle)


# -- blocked is a decision, not a graveyard --------------------------------

def test_block_records_the_reason_and_an_event(conn):
    queue.add_task(conn, "ingest", "Ingest 10k chunks")
    blocked = queue.block(conn, "ingest", "no corpus on a fresh clone")

    assert blocked["state"] == "blocked"
    assert blocked["result"] == "no corpus on a fresh clone"
    kinds = [row["kind"] for row in db.events(conn)]
    assert "error" in kinds


def test_a_block_needs_a_reason(conn):
    queue.add_task(conn, "ingest", "Ingest")
    with pytest.raises(ValueError):
        queue.block(conn, "ingest", "   ")


def test_blocking_an_unknown_task_raises(conn):
    with pytest.raises(KeyError):
        queue.block(conn, "nope", "reason")


def test_blocked_tasks_are_put_in_front_of_the_next_hour(conn):
    queue.add_task(conn, "ingest", "Ingest 10k chunks")
    queue.block(conn, "ingest", "no corpus on a fresh clone")

    bundle = cycle.handoff(conn)
    assert [task["slug"] for task in bundle["blocked"]] == ["ingest"]

    text = cycle.render_handoff(bundle)
    assert "Blocked — decide one of these this hour" in text
    assert "no corpus on a fresh clone" in text


def test_a_blocked_task_does_not_occupy_the_working_set(conn):
    queue.add_task(conn, "ingest", "Ingest")
    queue.block(conn, "ingest", "waiting on a corpus")
    assert queue.open_count(conn) == 0


def test_the_cli_can_block(conn, tmp_path):
    path = str(tmp_path / "cli.db")
    assert cli.main(["--db", path, "task", "add", "--slug", "t", "--title", "T"]) == 0
    assert cli.main(["--db", path, "task", "block", "--slug", "t",
                     "--why", "waiting on a corpus"]) == 0
    check = db.connect(path)
    assert queue.get(check, "t")["state"] == "blocked"
    check.close()


# -- the register must survive the snapshot --------------------------------

def test_the_dead_end_register_survives_an_export_and_import(tmp_path):
    """The bug this pins: approaches were written to a gitignored database and
    never exported, so every escalation died with the sandbox."""
    source = db.init(str(tmp_path / "source.db"))
    queue.add_task(source, "m2-tokenizer", "Train the 8192 BPE")
    queue.escalate(source, "m2-tokenizer", "hf tokenizers not installable",
                   "use the pure-python trainer")
    snap = str(tmp_path / "snap")
    written = export.snapshot(source, snap)

    assert "approaches.json" in written
    rows = json.load(open(os.path.join(snap, "approaches.json"), encoding="utf-8"))
    assert len(rows["approaches"]) == 2
    manifest = json.load(open(os.path.join(snap, "snapshot.json"), encoding="utf-8"))
    assert manifest["counts"]["approaches"] == 2
    source.close()

    fresh = db.init(str(tmp_path / "fresh.db"))
    added = export.import_snapshot(fresh, snap)
    assert added["approaches"] == 2
    assert len(queue.approaches(fresh, "m2-tokenizer")) == 2
    assert any("not installable" in line for line in queue.dead_ends(fresh, "m2-tokenizer"))
    fresh.close()


def test_importing_the_register_twice_adds_nothing(tmp_path):
    source = db.init(str(tmp_path / "source.db"))
    queue.add_task(source, "t", "T")
    queue.record_approach(source, "t", "try A", "failed", "it broke")
    snap = str(tmp_path / "snap")
    export.snapshot(source, snap)
    source.close()

    fresh = db.init(str(tmp_path / "fresh.db"))
    first = export.import_snapshot(fresh, snap)
    second = export.import_snapshot(fresh, snap)
    assert first["approaches"] == 1
    assert second["approaches"] == 0
    fresh.close()


def test_the_drop_guard_covers_the_register(tmp_path):
    """A snapshot that would lose a dead end must refuse, like every other table."""
    source = db.init(str(tmp_path / "source.db"))
    queue.add_task(source, "t", "T")
    queue.record_approach(source, "t", "try A", "failed", "it broke")
    snap = str(tmp_path / "snap")
    export.snapshot(source, snap)
    source.close()

    empty = db.init(str(tmp_path / "empty.db"))
    drops = export.shrinking_tables(empty, snap)
    assert "approaches" in drops
    empty.close()
