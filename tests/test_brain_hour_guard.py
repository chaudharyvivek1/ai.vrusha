"""The hour's first question: has another clone already taken it?

Cycle 2 was closed twice because two sandboxes restored two stores and nothing
looked at the branch before starting. What is checked here is that the guard
answers from the branch, refuses the two cases that actually happened, and leaves
no trace when it refuses — no database, no cycle, no file.

The second half is the store's own backstop: `cycle begin` must refuse a
`cycle_no` that already exists, because that number is the hour's identity.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, guard  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, check=True)


def _repo(tmp_path, cycles, generated_at, local_generated_at=None):
    """A repository with one commit of `brain/state`, and a local snapshot beside it."""
    repo = tmp_path / "repo"
    state = repo / "brain" / "state"
    state.mkdir(parents=True)
    (state / "snapshot.json").write_text(json.dumps(
        {"generated_at": generated_at, "schema_version": "1", "counts": {}}), encoding="utf-8")
    (state / "cycles.json").write_text(json.dumps({"cycles": cycles}), encoding="utf-8")
    _git(repo, "init", "-q", "-b", "ai-dev")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "state")

    local = tmp_path / "local"
    local.mkdir()
    (local / "snapshot.json").write_text(json.dumps(
        {"generated_at": local_generated_at or generated_at}), encoding="utf-8")
    return str(repo), str(local)


def _at(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _commit(repo, path, text, when):
    """Write one file and commit it with a fixed author and committer date."""
    target = os.path.join(str(repo), path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(text)
    env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True,
                   capture_output=True, env=env)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", path],
                   check=True, capture_output=True, env=env)


# -- the three refusals -----------------------------------------------------

def test_a_cycle_started_this_hour_refuses(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-04", "started_at": "2026-12-23T04:10:00Z",
         "ended_at": "2026-12-23T04:50:00Z", "status": "done", "summary": "ok"},
        {"cycle_no": 7, "agent": "hour-05", "started_at": "2026-12-23T05:20:00Z",
         "ended_at": None, "status": "running", "summary": ""},
    ], "2026-12-23T05:21:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "refused"
    assert report["cycle_no"] == 7
    assert report["reason"] == "this hour is already claimed by cycle 7"


def test_a_cycle_from_the_previous_hour_is_go(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 7, "agent": "hour-04", "started_at": "2026-12-23T04:20:00Z",
         "ended_at": "2026-12-23T04:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:51:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"
    assert report["cycle_no"] == 7
    assert "not in this hour" in report["reason"]


def test_a_newer_snapshot_on_the_branch_refuses(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 5, "agent": "hour-03", "started_at": "2026-12-23T03:05:00Z",
         "ended_at": "2026-12-23T03:40:00Z", "status": "done", "summary": "ok"},
    ], generated_at="2026-12-23T05:30:00Z", local_generated_at="2026-12-23T04:00:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "refused"
    assert "newer than this clone" in report["reason"]


def test_the_same_snapshot_is_go(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 5, "agent": "hour-03", "started_at": "2026-12-23T03:05:00Z",
         "ended_at": "2026-12-23T03:40:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"


def test_no_state_on_the_ref_is_go(tmp_path):
    repo = tmp_path / "empty"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "ai-dev")

    report = guard.check(ref="ai-dev", repo=str(repo), local_dir=str(tmp_path),
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"
    assert "no committed state" in report["reason"]


# -- the third refusal: code committed, state never exported ---------------

def test_code_committed_after_the_state_refuses(tmp_path):
    """The 09:00 defect: `vrusha/` moves at 05:10, the store still says 04:00."""
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-03", "started_at": "2026-12-23T03:10:00Z",
         "ended_at": "2026-12-23T03:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")
    _commit(repo, os.path.join("vrusha", "queue.py"), "WIP_CAP = 8\n",
            "2026-12-23T05:10:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "refused"
    assert "newer than its state" in report["reason"]
    assert report["remote_code_at"] == "2026-12-23T05:10:00Z"
    assert report["cycle_no"] == 6


def test_a_brain_commit_after_the_state_also_refuses(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-03", "started_at": "2026-12-23T03:10:00Z",
         "ended_at": "2026-12-23T03:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")
    _commit(repo, os.path.join("brain", "queue.py"), "WIP_CAP = 8\n",
            "2026-12-23T05:10:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "refused"


def test_the_export_commit_alone_does_not_refuse(tmp_path):
    """A correctly exported hour commits `brain/state/` after its code."""
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-03", "started_at": "2026-12-23T03:10:00Z",
         "ended_at": "2026-12-23T03:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")
    _commit(repo, os.path.join("brain", "state", "HANDOFF.md"), "# Handoff\n",
            "2026-12-23T04:00:20Z")
    _commit(repo, os.path.join("brain", "state", "tasks.json"), "{}",
            "2026-12-23T04:00:40Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"
    assert report["remote_code_at"] is None


def test_code_committed_before_the_state_is_go(tmp_path):
    """Code first, export after: the ordinary shape of a correct hour."""
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-03", "started_at": "2026-12-23T03:10:00Z",
         "ended_at": "2026-12-23T03:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")
    _commit(repo, os.path.join("vrusha", "queue.py"), "WIP_CAP = 8\n",
            "2026-12-23T03:50:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"
    assert report["remote_code_at"] == "2026-12-23T03:50:00Z"


def test_the_stale_state_refusal_exits_three_under_strict(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 6, "agent": "hour-03", "started_at": "2026-12-23T03:10:00Z",
         "ended_at": "2026-12-23T03:50:00Z", "status": "done", "summary": "ok"},
    ], "2026-12-23T04:00:00Z")
    _commit(repo, os.path.join("vrusha", "queue.py"), "WIP_CAP = 8\n",
            "2026-12-23T05:10:00Z")

    assert guard.main(["--repo", repo, "--ref", "ai-dev", "--local-dir", local,
                       "--strict"]) == 3


def test_a_stale_running_cycle_warns_but_does_not_refuse(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 4, "agent": "hour-02", "started_at": "2026-12-23T02:10:00Z",
         "ended_at": None, "status": "running", "summary": ""},
    ], "2026-12-23T03:00:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"
    assert report["warnings"]
    assert "never closed" in report["warnings"][0]


def test_a_soft_deleted_cycle_does_not_count(tmp_path):
    repo, local = _repo(tmp_path, [
        {"cycle_no": 8, "agent": "hour-05", "started_at": "2026-12-23T05:10:00Z",
         "ended_at": None, "status": "running", "summary": "",
         "deleted_at": "2026-12-23T05:12:00Z"},
    ], "2026-12-23T05:12:00Z")

    report = guard.check(ref="ai-dev", repo=repo, local_dir=local,
                         now=_at("2026-12-23T05:37:00Z"))

    assert report["status"] == "go"


# -- the clock --------------------------------------------------------------

def test_the_hour_window_is_the_utc_hour():
    start, end = guard.hour_window(_at("2026-12-23T05:37:49Z"))
    assert guard._iso(start) == "2026-12-23T05:00:00Z"
    assert end.minute == 59 and end.second == 59
    assert guard._iso(end) == "2026-12-23T05:59:59Z"


def test_the_window_follows_utc_not_local_time():
    # 00:30 IST is 19:00Z the previous day, and the hour must be that one.
    moment = datetime(2026, 12, 24, 0, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
    start, _ = guard.hour_window(moment)
    assert guard._iso(start) == "2026-12-23T19:00:00Z"


def test_parse_ts_accepts_both_spellings_and_refuses_junk():
    assert guard._iso(guard.parse_ts("2026-12-23T05:37:49Z")) == "2026-12-23T05:37:49Z"
    assert guard._iso(guard.parse_ts("2026-12-23T05:37:49+00:00")) == "2026-12-23T05:37:49Z"
    assert guard.parse_ts("not a time") is None
    assert guard.parse_ts(None) is None


# -- the CLI ----------------------------------------------------------------

def test_the_guard_creates_no_database(tmp_path):
    """A refused hour leaves no trace, and neither does an allowed one."""
    repo = tmp_path / "empty"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "ai-dev")
    database = tmp_path / "brain.db"

    code = cli.main(["--db", str(database), "guard", "--repo", str(repo),
                     "--ref", "ai-dev", "--local-dir", str(tmp_path)])

    assert code == 0
    assert not os.path.exists(str(database))


def test_a_refusal_exits_zero_unless_strict(tmp_path, capsys):
    start, _ = guard.hour_window(datetime.now(timezone.utc))
    repo, local = _repo(tmp_path, [
        {"cycle_no": 9, "agent": "hour-now", "started_at": guard._iso(start),
         "ended_at": None, "status": "running", "summary": ""},
    ], guard._iso(start))

    assert cli.main(["guard", "--repo", repo, "--ref", "ai-dev",
                     "--local-dir", local]) == 0
    assert cli.main(["guard", "--repo", repo, "--ref", "ai-dev",
                     "--local-dir", local, "--strict"]) == 3
    err = capsys.readouterr().err
    assert "this hour is already claimed by cycle 9" in err


def test_the_standalone_entry_point_prints_the_verdict(tmp_path, capsys):
    repo, local = _repo(tmp_path, [], "2026-12-23T04:00:00Z")
    code = guard.main(["--repo", repo, "--ref", "ai-dev", "--local-dir", local])
    out = capsys.readouterr().out
    assert code == 0
    assert "go:" in out


# -- the store's backstop ---------------------------------------------------

def test_cycle_begin_refuses_a_number_that_already_exists(conn):
    first = cycle.begin(conn, "hour-01")
    assert first["cycle_no"] == 1

    with pytest.raises(cycle.CycleExists):
        cycle.begin(conn, "hour-02", cycle_no=1)

    assert db.count(conn, "cycles") == 1
    assert cycle.current(conn)["agent"] == "hour-01"


def test_cycle_begin_still_numbers_densely(conn):
    assert cycle.begin(conn, "hour-01")["cycle_no"] == 1
    assert cycle.begin(conn, "hour-02")["cycle_no"] == 2
    assert cycle.begin(conn, "hour-03")["cycle_no"] == 3


def test_cycle_begin_refusal_exits_four(tmp_path, capsys):
    database = tmp_path / "brain.db"
    assert cli.main(["--db", str(database), "cycle", "begin", "--agent", "hour-01"]) == 0
    assert cli.main(["--db", str(database), "cycle", "begin", "--agent",
                     "hour-02", "--cycle-no", "1"]) == 4
    out = capsys.readouterr().out
    assert "already exists" in out


# -- the wiring: the prompt calls the guard, and the doc says what it does -----

def _step_one_block():
    """The STEP 1 section of the master prompt, as the scheduler receives it."""
    path = os.path.join(ROOT, "docs", "MASTER-PROMPT.md")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    start = text.index("STEP 1 — GET THE CODE")
    end = text.index("STEP 2 — RESTORE THE STORE")
    return text[start:end]


def test_the_prompt_calls_the_guard_in_step_one():
    block = _step_one_block()
    assert "python -m brain guard --strict" in block
    # After `pip install`, because that is when `python -m brain` resolves.
    assert block.index("pip install -q numpy pytest") < block.index("python -m brain guard")
    # Before STEP 2, which is the first write (`import` creates brain.db).
    assert "do not run `brain import`" in block


def test_the_prompt_says_a_refusal_exits_zero_and_touches_nothing():
    block = _step_one_block()
    assert "3" in block and "exit 0" in block.lower()
    for phrase in ("brain import", "open a cycle", "commit"):
        assert phrase in block.lower()
    assert "no database" in block.lower()


def test_the_guard_docstring_names_the_third_refusal():
    assert "The three refusals" in (guard.__doc__ or "")
    assert "code is newer than its state" in (guard.__doc__ or "")
    assert "brain/state/" in (guard.__doc__ or "")


def test_the_prompt_names_the_stale_state_refusal():
    """The doc the scheduler pastes says what the third refusal is."""
    block = " ".join(_step_one_block().lower().split())
    assert "code is newer than its state" in block
    assert "never ran `brain export`" in block


def test_the_documented_refusal_is_the_code_s_rc(tmp_path):
    """The doc promises rc 3 under `--strict`. Run the refusal and check it."""
    start, _ = guard.hour_window(datetime.now(timezone.utc))
    repo, local = _repo(tmp_path, [
        {"cycle_no": 7, "agent": "hour-now", "started_at": guard._iso(start),
         "ended_at": None, "status": "running", "summary": ""},
    ], guard._iso(start))
    assert cli.main(["guard", "--repo", repo, "--ref", "ai-dev",
                     "--local-dir", local, "--strict"]) == 3
    # The prompt's own line turns that 3 back into 0 for the scheduler.
    assert "exit 0" in _step_one_block().lower()
