"""The destination is (name, parent), and the shape that broke is built here.

On 2026-12-23T07:47:51Z a second folder named `03-notes` appeared inside
`09-inbox/`, and at 07:47:58Z the verifier's `verify-2026-12-23T07-50.md` was
uploaded into it — resolved by name, so the lookup found the wrong one and the
note became invisible to any reader listing the real room.

The two-folder shape is a fake here, with the two ids the drive actually holds,
so the regression is pinned without a network call: a resolver that matches on
name returns the duplicate, and the assertions below say so by demanding the real
one.

The mirror must be provable from the branch, not assumed from the folder.

Drive cannot be checked by the store — it is not a filesystem and it has no
transaction to read. So the store records the fact instead: which cycle last
succeeded in mirroring. `brain mirror check` then compares that against the latest
cycle, and a mirror that fell behind says so on the branch, where the next hour can
see it without touching Drive at all.

Why this exists: on 2026-12-23 the Drive folder was current to the minute for the
live state while `PLAN-V7.md`, `SCOPE.md` and the lane contract were absent
entirely. Nothing was broken and nothing complained — the mirror step simply never
covered `docs/`. A folder that is meant to be current and is not, with no detector,
is worse than one that never claimed to be.
"""

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import cli, cycle, db, mirror  # noqa: E402

#: The VrushaBrain root, and the one room a person writes.
BRAIN = "1cWjRyElRFtmhJ7O0bfnv0aiRgoxTSVyW"
INBOX = "1jX-mvKuAy-udkFJeDRlq3D_rh69tGYRh"

#: The real room, created at 04:10:57Z under the root.
REAL_NOTES = {"id": "1-6gGX6R4FHi-uEMAEZ7tBccNVpi-PPyI", "name": "03-notes", "parents": [BRAIN]}
#: The duplicate, created at 07:47:51Z inside 09-inbox, which took the verify note.
DUP_NOTES = {"id": "1GzAdpLaHayz8PJ8w6QUZJzDbokXVK3T1", "name": "03-notes", "parents": [INBOX]}

TWO_NOTES_FOLDERS = [
    REAL_NOTES,
    DUP_NOTES,
    {"id": INBOX, "name": "09-inbox", "parents": [BRAIN]},
    {"id": "handoff", "name": "01-handoff", "parents": [BRAIN]},
]


def test_two_folders_named_notes_resolve_to_the_one_under_the_root():
    assert mirror.resolve_room(TWO_NOTES_FOLDERS, "03-notes", BRAIN) == REAL_NOTES["id"]


def test_a_folder_with_the_right_name_and_the_wrong_parent_is_refused():
    """The 07:47 bug: name-only resolution returns the duplicate. This must not."""
    with pytest.raises(mirror.MirrorError) as error:
        mirror.resolve_room([DUP_NOTES, {"id": INBOX, "name": "09-inbox", "parents": [BRAIN]}],
                            "03-notes", BRAIN)
    message = str(error.value)
    assert "refusing to upload" in message
    assert INBOX in message, "the refusal must name the parent it found instead"
    assert "verify-2026-12-23T07-50.md" in message, "and the note it cost"


def test_a_missing_room_is_refused_rather_than_created():
    with pytest.raises(mirror.MirrorError) as error:
        mirror.resolve_room([{"id": "x", "name": "02-cycles", "parents": [BRAIN]}], "03-notes", BRAIN)
    assert "no folder named" in str(error.value)


def test_two_folders_under_the_root_are_ambiguous_not_first_match():
    second = {"id": "another", "name": "03-notes", "parents": [BRAIN]}
    with pytest.raises(mirror.MirrorError) as error:
        mirror.resolve_room([REAL_NOTES, second], "03-notes", BRAIN)
    assert "ambiguous" in str(error.value)


def test_a_name_outside_the_nine_rooms_is_refused():
    with pytest.raises(mirror.MirrorError):
        mirror.resolve_room(TWO_NOTES_FOLDERS, "10-scratch", BRAIN)


def test_upload_target_names_the_room_the_file_and_the_folder():
    target = mirror.upload_target("03-notes/verify-2026-12-23T07-50.md", TWO_NOTES_FOLDERS, BRAIN)
    assert target == {"room": "03-notes", "name": "verify-2026-12-23T07-50.md",
                      "folder_id": REAL_NOTES["id"]}


def test_the_incident_path_that_nested_one_room_inside_another_is_refused():
    """`09-inbox/03-notes/verify-x.md` is the path shape that put the note in the duplicate."""
    with pytest.raises(mirror.MirrorError) as error:
        mirror.split_room_path("09-inbox/03-notes/verify-2026-12-23T07-50.md")
    assert "nests the room" in str(error.value)


def test_a_path_with_no_room_and_a_room_with_no_file_are_refused():
    with pytest.raises(mirror.MirrorError):
        mirror.split_room_path("00-READ-ME-FIRST.md")
    with pytest.raises(mirror.MirrorError):
        mirror.split_room_path("03-notes")


def test_a_missing_parent_key_is_an_unknown_parent_not_a_match():
    no_parents = {"id": "y", "name": "03-notes"}
    with pytest.raises(mirror.MirrorError) as error:
        mirror.resolve_room([no_parents], "03-notes", BRAIN)
    assert "unknown parent" in str(error.value)


def test_the_nine_rooms_are_the_nine_the_contract_numbers():
    assert mirror.ROOMS == ("01-handoff", "02-cycles", "03-notes", "04-state", "05-db",
                            "06-metrics", "07-artifacts", "08-archive", "09-inbox")


@pytest.fixture()
def path(tmp_path):
    return str(tmp_path / "brain.db")


def test_a_fresh_store_has_never_been_mirrored(path):
    conn = db.init(path)
    assert db.get_meta(conn, "mirrored_cycle", "0") == "0"
    conn.close()


def test_marking_records_the_cycle_and_the_time(path):
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "did a thing")
    conn.close()

    assert cli.main(["--db", path, "mirror", "mark", "--cycle", "1"]) == 0

    conn = db.connect(path)
    assert db.get_meta(conn, "mirrored_cycle") == "1"
    assert db.get_meta(conn, "mirrored_at") != ""
    conn.close()


def test_check_is_clean_when_the_mirror_is_current(path):
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    assert cli.main(["--db", path, "mirror", "check"]) == 0


def test_check_fails_when_a_cycle_was_not_mirrored(path):
    """The exact failure this exists for: an hour finished, the folder did not."""
    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    cycle.begin(conn, "hour-02")
    cycle.end(conn, 2, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    assert cli.main(["--db", path, "mirror", "check"]) == 1


def test_check_reports_how_far_behind(path, capsys):
    conn = db.init(path)
    for number in (1, 2, 3):
        cycle.begin(conn, f"hour-0{number}")
        cycle.end(conn, number, "done", "")
    conn.close()

    cli.main(["--db", path, "mirror", "mark", "--cycle", "1"])
    capsys.readouterr()
    cli.main(["--db", path, "mirror", "check"])
    out = capsys.readouterr().out
    assert "2 cycle(s) finished but were not mirrored" in out


def test_the_mark_survives_a_snapshot_round_trip(path, tmp_path):
    """The mark lives in meta, and meta is not exported — so it must be re-derived.

    This test pins the limitation rather than hiding it: `mirrored_cycle` is a
    local claim about a folder outside the store, and the next hour rebuilds the
    store from the branch. So the builder re-marks after every mirror, and a mark
    lost on import shows up as a stale mirror rather than as silence.
    """
    from brain import export

    conn = db.init(path)
    cycle.begin(conn, "hour-01")
    cycle.end(conn, 1, "done", "")
    db.set_meta(conn, "mirrored_cycle", "1")
    snap = str(tmp_path / "snap")
    export.snapshot(conn, snap)
    conn.close()

    fresh = db.init(str(tmp_path / "fresh.db"))
    export.import_snapshot(fresh, snap)
    assert db.get_meta(fresh, "mirrored_cycle", "0") == "0"
    fresh.close()
