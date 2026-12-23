"""The hour: the queue, the cycle, the handoff, and the server in front of them.

What is checked here is the thing the whole design exists for — **a fresh agent,
given nothing but the store, can find out what to do next and what the last hour
learned.** Everything else is plumbing around that sentence.
"""
import json
import os
import sys
import threading
import urllib.request

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import api, cli, cycle, db, export, queue  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


# -- queue ------------------------------------------------------------------

def test_adding_the_same_task_twice_keeps_one(conn):
    queue.add_task(conn, "train-tiny", "Train the tiny preset")
    queue.add_task(conn, "train-tiny", "Train the tiny preset", priority=90)
    assert queue.stats(conn)["pending"] == 1


def test_priority_then_age_decides_the_order(conn):
    queue.add_task(conn, "low", "Low", priority=10)
    queue.add_task(conn, "high", "High", priority=90)
    queue.add_task(conn, "mid-a", "Mid A", priority=50)
    queue.add_task(conn, "mid-b", "Mid B", priority=50)

    order = [queue.claim(conn, "hour")["slug"] for _ in range(4)]
    assert order == ["high", "mid-a", "mid-b", "low"]


def test_a_priority_outside_the_range_is_refused(conn):
    with pytest.raises(ValueError):
        queue.add_task(conn, "x", "X", priority=140)


def test_claiming_takes_the_task_off_the_queue(conn):
    queue.add_task(conn, "one", "One")
    claimed = queue.claim(conn, "hour-01")
    assert claimed["slug"] == "one"
    assert claimed["state"] == "active"
    assert claimed["owner"] == "hour-01"
    assert claimed["attempts"] == 1
    assert queue.claim(conn, "hour-02") is None


def test_an_expired_lease_is_released_to_the_next_hour(conn):
    """The reason a lease exists: an hour that dies must not hold a task forever."""
    queue.add_task(conn, "one", "One")
    queue.claim(conn, "hour-01")
    conn.execute("UPDATE tasks SET lease_until = '2000-01-01T00:00:00Z' WHERE slug = 'one'")

    reclaimed = queue.claim(conn, "hour-02")
    assert reclaimed["owner"] == "hour-02"
    assert reclaimed["attempts"] == 2


def test_a_live_lease_is_respected(conn):
    queue.add_task(conn, "one", "One")
    queue.claim(conn, "hour-01", lease_seconds=3600)
    assert queue.claim(conn, "hour-02") is None


def test_completing_a_task_records_the_result(conn):
    queue.add_task(conn, "one", "One")
    queue.claim(conn, "hour-01")
    done = queue.complete(conn, "one", "trained, loss 2.31", "done")

    assert done["state"] == "done"
    assert done["result"] == "trained, loss 2.31"
    assert done["owner"] is None
    assert queue.stats(conn)["done"] == 1
    assert [row["kind"] for row in db.events(conn)] == ["progress"]


def test_failing_a_task_is_a_state_not_an_absence(conn):
    queue.add_task(conn, "one", "One")
    queue.claim(conn, "hour-01")
    failed = queue.complete(conn, "one", "torch missing", "failed")

    assert failed["state"] == "failed"
    assert queue.stats(conn)["failed"] == 1
    assert [row["kind"] for row in db.events(conn)] == ["error"]


def test_releasing_keeps_the_attempt_count(conn):
    queue.add_task(conn, "one", "One")
    queue.claim(conn, "hour-01")
    released = queue.release(conn, "one", "ran out of the hour")

    assert released["state"] == "pending"
    assert released["attempts"] == 1
    assert released["result"] == "ran out of the hour"


def test_completing_an_unknown_task_raises(conn):
    with pytest.raises(KeyError):
        queue.complete(conn, "nope", "", "done")


def test_a_task_cannot_be_completed_as_anything_odd(conn):
    queue.add_task(conn, "one", "One")
    with pytest.raises(ValueError):
        queue.complete(conn, "one", "", "pending")


# -- cycle ------------------------------------------------------------------

def test_cycle_numbers_are_dense_and_never_reused(conn):
    assert cycle.begin(conn, "hour-01")["cycle_no"] == 1
    cycle.end(conn, 1, "done", "first")
    assert cycle.begin(conn, "hour-02")["cycle_no"] == 2


def test_a_cycle_always_ends_in_a_state(conn):
    with pytest.raises(RuntimeError):
        with cycle.run(conn, "hour-01"):
            raise RuntimeError("the worker blew up")

    last = cycle.current(conn)
    assert last["status"] == "failed"
    assert "RuntimeError" in last["summary"]
    assert last["ended_at"] is not None


def test_a_clean_cycle_ends_done(conn):
    with cycle.run(conn, "hour-01") as running:
        assert running["status"] == "running"
    assert cycle.current(conn)["status"] == "done"


def test_the_handoff_carries_what_the_next_hour_needs(conn):
    db.set_meta(conn, "goal", "train a CPU-only model")
    with cycle.run(conn, "hour-01") as running:
        db.add_note(conn, "note-1", "Tokenizer decided", "byte-level BPE, vocab 8192",
                    running["cycle_no"])
        queue.add_task(conn, "train-tiny", "Train the tiny preset", priority=80)
        queue.claim(conn, "hour-01")
        queue.complete(conn, "train-tiny", "40 steps, loss 2.31", "done")
        queue.add_task(conn, "eval-tiny", "Evaluate on heldout", priority=70)
        db.add_metric(conn, "answer", 0.149, n=1259, ci_low=0.13, ci_high=0.17)

    bundle = cycle.handoff(conn)
    assert bundle["state"]["goal"] == "train a CPU-only model"
    assert bundle["next_task"]["slug"] == "eval-tiny"
    assert bundle["cycles"][0]["summary"] == ""
    assert bundle["notes"][0]["title"] == "Tokenizer decided"
    assert bundle["metrics"][0]["ci_high"] == 0.17
    assert bundle["task_counts"]["done"] == 1


def test_the_handoff_renders_as_markdown_a_person_can_read(conn):
    db.set_meta(conn, "goal", "train a CPU-only model")
    queue.add_task(conn, "eval-tiny", "Evaluate on heldout")
    db.add_note(conn, "n", "A note", "the body of the note")
    db.add_metric(conn, "answer", 0.149, n=1259, ci_low=0.13, ci_high=0.17)

    text = cycle.render_handoff(cycle.handoff(conn))
    assert "# Handoff" in text
    assert "train a CPU-only model" in text
    assert "`eval-tiny`" in text
    assert "the body of the note" in text
    assert "[0.13, 0.17]" in text


def test_the_handoff_on_an_empty_store_says_so(conn):
    text = cycle.render_handoff(cycle.handoff(conn))
    assert "No cycle has run yet" in text
    assert "The queue is empty" in text


def test_reading_the_handoff_twice_changes_nothing(conn):
    queue.add_task(conn, "one", "One")
    before = db.summary(conn)
    cycle.handoff(conn)
    cycle.handoff(conn)
    assert db.summary(conn)["cycle_no"] == before["cycle_no"]
    assert queue.stats(conn)["pending"] == 1


# -- export -----------------------------------------------------------------

def test_the_snapshot_writes_every_file(conn, tmp_path):
    queue.add_task(conn, "one", "One")
    db.add_note(conn, "n", "T", "B")
    out = tmp_path / "state"
    written = export.snapshot(conn, str(out))

    for name in ("state.json", "tasks.json", "notes.json", "metrics.json",
                 "cycles.json", "events.json"):
        assert os.path.exists(written[name]), name
        assert json.loads(open(written[name], encoding="utf-8").read()) is not None

    state = json.loads(open(written["state.json"], encoding="utf-8").read())
    assert state["tasks_open"] == 1


def test_the_handoff_file_is_written_for_a_person(conn, tmp_path):
    db.set_meta(conn, "goal", "the goal")
    path = export.write_handoff(conn, str(tmp_path / "HANDOFF.md"))
    assert "the goal" in open(path, encoding="utf-8").read()


# -- the JSON server --------------------------------------------------------

@pytest.fixture()
def server(tmp_path):
    path = str(tmp_path / "served.db")
    db.init(path).close()
    httpd = api.make_server(path, port=0)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    host, port = httpd.server_address[:2]
    yield f"http://{host}:{port}", path
    httpd.shutdown()
    httpd.server_close()


def _get(url):
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def _post(url, payload):
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def test_the_server_indexes_its_own_routes(server):
    base, _ = server
    index = _get(base + "/")
    assert "GET" in index["routes"] and "POST" in index["routes"]


def test_health_reports_the_file(server):
    base, path = server
    assert _get(base + "/health")["ok"] is True


def test_a_task_added_over_http_is_claimable_over_http(server):
    base, _ = server
    _post(base + "/task", {"slug": "one", "title": "One", "priority": 70})
    assert _get(base + "/tasks/next")["task"]["slug"] == "one"

    claimed = _post(base + "/claim", {"agent": "hour-01"})["task"]
    assert claimed["owner"] == "hour-01"
    assert _post(base + "/claim", {"agent": "hour-02"})["task"] is None


def test_state_over_http_matches_the_store(server):
    base, _ = server
    _post(base + "/task", {"slug": "one", "title": "One"})
    _post(base + "/claim", {"agent": "hour-01"})
    _post(base + "/complete", {"slug": "one", "status": "done", "summary": "ok"})
    state = _get(base + "/state")
    assert state["tasks_done"] == 1


def test_a_note_and_a_metric_over_http(server):
    base, _ = server
    _post(base + "/note", {"title": "Decided", "body": "byte-level BPE"})
    _post(base + "/metric", {"name": "answer", "value": 0.149, "n": 1259,
                             "ci_low": 0.13, "ci_high": 0.17})
    assert _get(base + "/notes")["notes"][0]["title"] == "Decided"
    assert _get(base + "/metrics")["metrics"][0]["ci_high"] == 0.17


def test_the_handoff_is_available_over_http(server):
    base, _ = server
    _post(base + "/task", {"slug": "one", "title": "One"})
    bundle = _get(base + "/handoff")
    assert bundle["next_task"]["slug"] == "one"


def test_a_bad_request_is_a_400_not_a_crash(server):
    base, _ = server
    with pytest.raises(urllib.error.HTTPError) as caught:
        _post(base + "/complete", {})
    assert caught.value.code == 400


# -- the CLI ----------------------------------------------------------------

def test_the_cli_runs_a_whole_hour(tmp_path):
    path = str(tmp_path / "cli.db")
    assert cli.main(["--db", path, "task", "add", "--slug", "one", "--title", "One"]) == 0
    assert cli.main(["--db", path, "claim", "--agent", "hour-01"]) == 0
    assert cli.main(["--db", path, "done", "--slug", "one", "--summary", "ok"]) == 0
    assert cli.main(["--db", path, "handoff"]) == 0
    assert cli.main(["--db", path, "status"]) == 0
    assert cli.main(["--db", path, "export", "--dir", str(tmp_path / "state")]) == 0
    assert os.path.exists(tmp_path / "state" / "HANDOFF.md")


def test_the_cli_refuses_a_body_that_is_not_json(tmp_path):
    path = str(tmp_path / "cli.db")
    assert cli.main(["--db", path, "event", "add", "--kind", "x", "--body", "not json"]) == 2


# -- the goal, which lives in meta and not in a prompt ----------------------

def test_the_cli_records_the_goal_and_reads_it_back(tmp_path, capsys):
    """`m0-set-goal`. The goal is the one fact every hour needs and none can re-derive."""
    path = str(tmp_path / "goal.db")
    assert cli.main(["--db", path, "goal", "set", "--text",
                     "compose answers from retrieved passages on a 2 GB CPU box"]) == 0
    capsys.readouterr()
    assert cli.main(["--db", path, "goal", "show"]) == 0
    shown = capsys.readouterr().out
    assert "compose answers from retrieved passages" in shown

    conn = db.init(path)
    try:
        assert db.summary(conn)["goal"].startswith("compose answers")
    finally:
        conn.close()


def test_an_empty_goal_is_refused_and_nothing_is_written(tmp_path, capsys):
    path = str(tmp_path / "goal.db")
    assert cli.main(["--db", path, "goal", "set", "--text", "   "]) == 2
    capsys.readouterr()
    conn = db.init(path)
    try:
        assert db.get_meta(conn, "goal") == ""
    finally:
        conn.close()


def test_the_goal_reaches_status_and_the_handoff(tmp_path, capsys):
    path = str(tmp_path / "goal.db")
    cli.main(["--db", path, "goal", "set", "--text", "one small model that composes"])
    capsys.readouterr()
    assert cli.main(["--db", path, "status"]) == 0
    assert "one small model that composes" in capsys.readouterr().out
    assert cli.main(["--db", path, "handoff"]) == 0
    assert "one small model that composes" in capsys.readouterr().out
