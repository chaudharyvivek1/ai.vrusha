"""The dead-end register: what was tried, why it died, and what not to repeat.

The rule this encodes: **a task retried with the same approach is not a retry, it
is the same failure again.** `fail` says a task cannot be done as specified;
`escalate` says *this way* of doing it cannot, and names the next way. The
difference is the whole point, and these tests hold it.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, queue  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


def test_an_approach_is_recorded_with_its_verdict(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE")
    queue.record_approach(conn, "m2-tokenizer", "hf tokenizers", "failed",
                          "not installable on this box")
    rows = queue.approaches(conn, "m2-tokenizer")
    assert len(rows) == 1
    assert rows[0]["verdict"] == "failed"
    assert rows[0]["why"] == "not installable on this box"


def test_a_verdict_outside_the_closed_set_is_refused(conn):
    with pytest.raises(ValueError):
        queue.record_approach(conn, "t", "x", "probably fine")


def test_an_empty_approach_records_nothing(conn):
    with pytest.raises(ValueError):
        queue.record_approach(conn, "t", "   ", "failed")


def test_escalating_returns_the_task_to_the_queue(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE")
    queue.claim(conn, "hour-01")

    result = queue.escalate(conn, "m2-tokenizer",
                            "pure-python BPE is 40 minutes on 10M chars",
                            "train the BPE once, cache the merges to a file")

    assert result["task"]["state"] == "pending"
    assert result["task"]["owner"] is None
    assert result["task"]["attempts"] == 1
    assert result["next_approach"].startswith("train the BPE once")


def test_escalating_records_both_the_dead_end_and_the_next_way(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE")
    queue.escalate(conn, "m2-tokenizer", "hf tokenizers not installable",
                   "use the pure-python trainer")

    rows = queue.approaches(conn, "m2-tokenizer")
    verdicts = {row["verdict"] for row in rows}
    assert verdicts == {"failed", "trying"}
    assert any("not installable" in row["why"] for row in rows)


def test_the_dead_ends_are_what_the_next_hour_must_not_repeat(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE")
    queue.escalate(conn, "m2-tokenizer", "hf tokenizers not installable",
                   "use the pure-python trainer")
    queue.escalate(conn, "m2-tokenizer", "pure-python is 40 minutes",
                   "cache the merges")

    dead_ends = queue.dead_ends(conn, "m2-tokenizer")
    assert len(dead_ends) == 2
    assert any("not installable" in line for line in dead_ends)
    assert any("40 minutes" in line for line in dead_ends)


def test_an_escalation_needs_a_reason_and_a_next_step(conn):
    queue.add_task(conn, "t", "T")
    with pytest.raises(ValueError):
        queue.escalate(conn, "t", "  ", "try something else")
    with pytest.raises(ValueError):
        queue.escalate(conn, "t", "it did not work", "   ")


def test_escalating_an_unknown_task_raises(conn):
    with pytest.raises(KeyError):
        queue.escalate(conn, "nope", "reason", "next")


def test_an_escalation_is_a_decision_on_the_record(conn):
    queue.add_task(conn, "t", "T")
    queue.escalate(conn, "t", "the API path is wrong", "use the local file", cycle_no=4)

    events = [dict(row) for row in db.events(conn)]
    decisions = [event for event in events if event["kind"] == "decision"]
    assert len(decisions) == 1
    assert json.loads(decisions[0]["body"])["next"] == "use the local file"
    assert decisions[0]["cycle_no"] == 4


def test_the_handoff_carries_the_dead_ends_for_the_next_task(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE", priority=90)
    queue.add_task(conn, "m3-dataset", "Shards", priority=10)
    queue.escalate(conn, "m2-tokenizer", "hf tokenizers not installable",
                   "use the pure-python trainer")

    bundle = cycle.handoff(conn)
    assert bundle["next_task"]["slug"] == "m2-tokenizer"
    assert len(bundle["tried"]) == 1
    assert "not installable" in bundle["tried"][0]


def test_the_rendered_handoff_says_do_not_repeat(conn):
    queue.add_task(conn, "m2-tokenizer", "Train the 8192 BPE")
    queue.escalate(conn, "m2-tokenizer", "hf tokenizers not installable",
                   "use the pure-python trainer")

    text = cycle.render_handoff(cycle.handoff(conn))
    assert "Already tried on this task" in text
    assert "not installable" in text
    assert "same failure twice" in text


def test_a_task_with_no_dead_ends_says_nothing_about_them(conn):
    queue.add_task(conn, "fresh", "A fresh task")
    bundle = cycle.handoff(conn)
    assert bundle["tried"] == []
    assert "Already tried" not in cycle.render_handoff(bundle)


def test_a_dead_end_survives_a_soft_delete_and_a_restore(conn):
    """The reason a rejected approach is kept: six months on, the question
    'did we try Rust?' has an answer with a reason attached."""
    queue.add_task(conn, "t", "T")
    queue.record_approach(conn, "t", "rewrite the hot loop in Rust", "failed",
                          "3x on one function, and 3x was not the bottleneck")
    row_id = queue.approaches(conn, "t")[0]["id"]

    db.soft_delete(conn, "approaches", "id = ?", (row_id,))
    assert queue.approaches(conn, "t") == []

    db.restore(conn, "approaches", "id = ?", (row_id,))
    assert queue.approaches(conn, "t")[0]["why"].startswith("3x on one function")


def test_the_cli_escalates_and_lists(conn, tmp_path):
    path = str(tmp_path / "cli.db")
    assert cli.main(["--db", path, "task", "add", "--slug", "t", "--title", "T"]) == 0
    assert cli.main(["--db", path, "task", "escalate", "--slug", "t",
                     "--why", "the API path is wrong", "--next", "use the local file"]) == 0
    assert cli.main(["--db", path, "approach", "list", "--slug", "t"]) == 0

    check = db.connect(path)
    assert len(queue.approaches(check, "t")) == 2
    assert queue.get(check, "t")["state"] == "pending"
    check.close()
