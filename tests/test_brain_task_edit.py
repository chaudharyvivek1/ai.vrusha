"""A spec is a hypothesis, and the queue must be able to correct one.

The gap this closes was observed in cycle 7 (2026-12-23, 09:39Z). `m1-corpus-supply`
existed to produce the number `m1-ingest-10k` was blocked on, and when the number
arrived it falsified half of `m1-ingest-10k`'s spec: "10,000 chunks" alone is the
wrong acceptance test, because the same 10,000 chunks is 5.9 MB of dense repo prose
or 29.8 MB of book prose. The corrected floor had to go into the task, and the
queue had no verb for it — only add, claim, complete, release, block and escalate.

So the fix is one verb, and these tests hold its boundary: it rewrites the words and
nothing else, and it refuses the two rewrites that would corrupt the record.
"""
import json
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


def test_a_spec_can_be_replaced(conn):
    queue.add_task(conn, "m1-ingest-10k", "Ingest 10k chunks", "ingest 10,000 chunks")
    task = queue.edit(conn, "m1-ingest-10k", spec="ingest 10,000 unique chunks and 24 MB")
    assert task["spec"] == "ingest 10,000 unique chunks and 24 MB"


def test_an_edit_does_not_touch_the_lease_or_the_attempts(conn):
    queue.add_task(conn, "t", "T", "old spec", priority=50)
    queue.claim(conn, "hour-09")
    before = queue.get(conn, "t")
    after = queue.edit(conn, "t", spec="new spec", priority=70)
    assert after["state"] == before["state"] == "active"
    assert after["owner"] == "hour-09"
    assert after["attempts"] == before["attempts"] == 1
    assert after["lease_until"] == before["lease_until"]
    assert after["priority"] == 70


def test_a_done_task_cannot_have_its_spec_rewritten(conn):
    queue.add_task(conn, "t", "T", "what was built")
    queue.claim(conn, "hour-09")
    queue.complete(conn, "t", "built it", "done")
    with pytest.raises(ValueError):
        queue.edit(conn, "t", spec="something else entirely")
    assert queue.get(conn, "t")["spec"] == "what was built"


def test_an_edit_with_no_field_is_refused(conn):
    queue.add_task(conn, "t", "T", "spec")
    with pytest.raises(ValueError):
        queue.edit(conn, "t")


def test_an_empty_spec_is_refused(conn):
    queue.add_task(conn, "t", "T", "spec")
    with pytest.raises(ValueError):
        queue.edit(conn, "t", spec="   ")
    assert queue.get(conn, "t")["spec"] == "spec"


def test_a_priority_outside_the_range_is_refused(conn):
    queue.add_task(conn, "t", "T", "spec")
    with pytest.raises(ValueError):
        queue.edit(conn, "t", priority=101)


def test_editing_an_unknown_task_raises(conn):
    with pytest.raises(KeyError):
        queue.edit(conn, "nope", spec="x")


def test_the_cli_reaches_the_verb(tmp_path):
    path = str(tmp_path / "brain.db")
    assert cli.main(["--db", path, "task", "add", "--slug", "t", "--title", "T"]) == 0
    assert cli.main(["--db", path, "task", "edit", "--slug", "t",
                     "--spec", "the corrected floor"]) == 0
    conn = db.init(path)
    try:
        assert queue.get(conn, "t")["spec"] == "the corrected floor"
    finally:
        conn.close()
