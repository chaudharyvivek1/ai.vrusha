"""The manifest is checked at import time, or it is decoration.

`brain/state/snapshot.json` has always claimed a row count and a sha256 per file.
Until this check existed, only a person comparing numbers by hand read them: on
2026-12-23 a `tasks.json` cut from 40 rows to 5 imported cleanly, exit 0, and the
hour went on with a store missing 35 tasks. Nothing raised, because a store that is
short looks exactly like a store that is quiet.

These tests pin both halves of the guard, and they pin the escape hatches too — a
partial snapshot with no manifest is still a legitimate fresh-hour case, and
`--no-check` still imports, loudly.
"""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, export, queue  # noqa: E402


@pytest.fixture()
def snap(tmp_path):
    """A real snapshot with history in it: three tasks, one note, one cycle."""
    conn = db.init(str(tmp_path / "source.db"))
    db.set_meta(conn, "goal", "a store that knows what it holds")
    with cycle.run(conn, "hour-01", summary="the hour that made the snapshot"):
        queue.add_task(conn, "task-a", "Task A")
        queue.add_task(conn, "task-b", "Task B", priority=90)
        queue.add_task(conn, "task-c", "Task C", priority=10)
        db.add_note(conn, "n1", "A note", "its body", 1)
    out = str(tmp_path / "snap")
    export.snapshot(conn, out)
    conn.close()
    return out


def _load(snap, name):
    with open(os.path.join(snap, name), encoding="utf-8") as handle:
        return json.load(handle)


def _save(snap, name, payload):
    with open(os.path.join(snap, name), "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)


def _rehash(snap, name):
    """Make a hand-edited file look untouched, so one defect is tested at a time."""
    with open(os.path.join(snap, "snapshot.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    with open(os.path.join(snap, name), "rb") as handle:
        manifest["sha256"][name] = hashlib.sha256(handle.read()).hexdigest()
    _save(snap, "snapshot.json", manifest)


def test_a_clean_snapshot_verifies_and_imports(tmp_path, snap):
    verdict = export.verify_snapshot(snap)
    assert verdict["checked"] is True
    assert verdict["ok"] is True, verdict["problems"]

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", snap]) == 0
    conn = db.connect(target)
    assert db.count(conn, "tasks") == 3
    conn.close()


def test_a_truncated_file_is_refused_before_a_row_is_written(tmp_path, snap):
    """The exact 2026-12-23 shape: tasks.json cut to one row, manifest untouched."""
    payload = _load(snap, "tasks.json")
    payload["tasks"] = payload["tasks"][:1]
    _save(snap, "tasks.json", payload)

    target = str(tmp_path / "fresh.db")
    code = cli.main(["--db", target, "import", "--dir", snap])
    assert code == 5, "a snapshot that disagrees with its manifest must not import"

    conn = db.connect(target)
    assert db.count(conn, "tasks") == 0, "the refusal must come before the import"
    conn.close()


def test_the_refusal_names_the_table_and_both_numbers(tmp_path, snap):
    payload = _load(snap, "tasks.json")
    payload["tasks"] = payload["tasks"][:1]
    _save(snap, "tasks.json", payload)

    verdict = export.verify_snapshot(snap)
    assert verdict["problems"]["rows"]["tasks"] == {"manifest": 3, "file": 1}
    message = export.describe_disagreement(snap, verdict["problems"])
    assert "tasks: manifest says 3 rows, the file holds 1" in message


def test_a_hand_edited_file_is_caught_by_its_hash_even_when_the_counts_hold(tmp_path, snap):
    """Same number of rows, different bytes: the count check cannot see this one."""
    payload = _load(snap, "notes.json")
    payload["notes"][0]["body"] = "a body nobody wrote in that hour"
    _save(snap, "notes.json", payload)

    verdict = export.verify_snapshot(snap)
    assert verdict["ok"] is False
    assert "notes.json" in verdict["problems"]["sha256"]
    assert verdict["problems"]["rows"] == {}

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", snap]) == 5


def test_a_file_the_manifest_names_but_the_directory_lost_is_refused(tmp_path, snap):
    os.remove(os.path.join(snap, "metrics.json"))
    verdict = export.verify_snapshot(snap)
    assert "metrics.json" in verdict["problems"]["missing"]
    assert cli.main(["--db", str(tmp_path / "fresh.db"), "import", "--dir", snap]) == 5


def test_an_import_that_comes_up_short_is_refused_even_when_the_file_is_whole(tmp_path, snap):
    """Two rows, one slug: the file is intact, the manifest's count is not reached."""
    payload = _load(snap, "tasks.json")
    payload["tasks"].append(dict(payload["tasks"][0]))  # a duplicate slug
    _save(snap, "tasks.json", payload)
    _rehash(snap, "tasks.json")
    with open(os.path.join(snap, "snapshot.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    manifest["counts"]["tasks"] = len(payload["tasks"])
    _save(snap, "snapshot.json", manifest)

    assert export.verify_snapshot(snap)["ok"] is True, "the file itself is consistent"

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", snap]) == 6
    conn = db.connect(target)
    assert db.count(conn, "tasks") == 3, "the natural-key check kept the duplicate out"
    conn.close()


def test_a_snapshot_with_no_manifest_still_imports_and_says_so(tmp_path, snap, capsys):
    """A brand-new hour may find only some of the files. That is not a disagreement."""
    os.remove(os.path.join(snap, "snapshot.json"))

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", snap]) == 0
    err = capsys.readouterr().err
    assert "nothing was verified" in err

    conn = db.connect(target)
    assert db.count(conn, "tasks") == 3
    conn.close()


def test_no_check_imports_a_short_snapshot_on_purpose(tmp_path, snap):
    """The escape hatch is explicit, and it still refuses to be silent."""
    payload = _load(snap, "tasks.json")
    payload["tasks"] = payload["tasks"][:1]
    _save(snap, "tasks.json", payload)

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", snap, "--no-check"]) == 0
    conn = db.connect(target)
    assert db.count(conn, "tasks") == 1
    conn.close()


def test_the_committed_state_verifies(tmp_path):
    """The check must be green on the repository's own snapshot, or it is a wall."""
    state = os.path.join(ROOT, "brain", "state")
    verdict = export.verify_snapshot(state)
    assert verdict["checked"] is True
    assert verdict["ok"] is True, verdict["problems"]

    target = str(tmp_path / "fresh.db")
    assert cli.main(["--db", target, "import", "--dir", state]) == 0
    assert export.imported_short(db.connect(target), state) == {}
