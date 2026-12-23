"""The store's four promises, each one a test.

The promises are in `brain/schema.sql`: nothing is hard-deleted, identical bytes
are stored once, an address is never silently re-pointed, and a measurement
carries its interval. A promise without a test is a comment.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import db  # noqa: E402


@pytest.fixture()
def conn(tmp_path):
    connection = db.init(str(tmp_path / "brain.db"))
    yield connection
    connection.close()


def test_init_creates_every_table(conn):
    names = {row["name"] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    for table in ("meta", "cycles", "tasks", "events", "notes", "blobs", "addresses", "metrics"):
        assert table in names, f"{table} is missing"


def test_a_deleted_row_still_exists(conn):
    """Soft delete: the row leaves every default read, and never leaves the file."""
    note_id = db.add_note(conn, "decision-1", "A decision", "we chose the smaller model")
    assert db.count(conn, "notes") == 1

    assert db.soft_delete(conn, "notes", "id = ?", (note_id,)) == 1
    assert db.count(conn, "notes") == 0
    assert db.count(conn, "notes", include_deleted=True) == 1

    row = conn.execute("SELECT deleted_at FROM notes WHERE id = ?", (note_id,)).fetchone()
    assert row["deleted_at"] is not None


def test_a_deleted_row_can_be_restored(conn):
    note_id = db.add_note(conn, "decision-2", "Another", "body")
    db.soft_delete(conn, "notes", "id = ?", (note_id,))
    assert db.restore(conn, "notes", "id = ?", (note_id,)) == 1
    assert db.count(conn, "notes") == 1
    assert [row["id"] for row in db.notes(conn)] == [note_id]


def test_soft_delete_refuses_a_table_without_deleted_at(conn):
    with pytest.raises(ValueError):
        db.soft_delete(conn, "events", "id = 1")
    with pytest.raises(ValueError):
        db.soft_delete(conn, "meta", "key = 'goal'")


def test_identical_bytes_are_stored_once(conn):
    payload = b"the pricing page has three plans"
    first = db.put_blob(conn, payload, "document")
    second = db.put_blob(conn, payload, "document")

    assert first == second
    assert db.count(conn, "blobs") == 1
    assert db.get_blob(conn, first)["refs"] == 2
    assert db.get_blob(conn, first)["bytes"] == len(payload)


def test_different_bytes_get_different_addresses_of_storage(conn):
    a = db.put_blob(conn, b"one")
    b = db.put_blob(conn, b"two")
    assert a != b
    assert db.count(conn, "blobs") == 2


def test_an_address_reused_with_the_same_bytes_is_a_no_op(conn):
    sha = db.put_blob(conn, b"pricing page")
    db.put_address(conn, "doc:12", sha, "document", "pricing page")
    db.put_address(conn, "doc:12", sha, "document", "pricing page, annual")

    assert db.count(conn, "addresses") == 1
    row = db.get_address(conn, "doc:12")
    assert row["sha256"] == sha
    assert row["label"] == "pricing page, annual"


def test_an_address_pointed_at_different_bytes_raises(conn):
    """A citation that quietly changed what it cites is worse than a failure."""
    first = db.put_blob(conn, b"version one")
    second = db.put_blob(conn, b"version two")
    db.put_address(conn, "doc:12", first)

    with pytest.raises(db.AddressConflict):
        db.put_address(conn, "doc:12", second)

    assert db.get_address(conn, "doc:12")["sha256"] == first


def test_two_addresses_can_share_one_blob(conn):
    sha = db.put_blob(conn, b"shared text")
    db.put_address(conn, "doc:1", sha)
    db.put_address(conn, "chunk:1:0", sha)
    assert [row["addr"] for row in db.addresses_for(conn, sha)] == ["chunk:1:0", "doc:1"]


def test_an_address_needs_a_blob(conn):
    with pytest.raises(KeyError):
        db.put_address(conn, "doc:99", "0" * 64)


def test_a_deleted_address_still_resolves_after_restore(conn):
    sha = db.put_blob(conn, b"x")
    db.put_address(conn, "doc:7", sha)
    db.soft_delete(conn, "addresses", "addr = ?", ("doc:7",))
    assert db.get_address(conn, "doc:7") is None
    db.restore(conn, "addresses", "addr = ?", ("doc:7",))
    assert db.get_address(conn, "doc:7")["sha256"] == sha


def test_a_metric_needs_both_interval_ends(conn):
    with pytest.raises(ValueError):
        db.add_metric(conn, "answer", 0.149, ci_low=0.13)
    with pytest.raises(ValueError):
        db.add_metric(conn, "answer", 0.149, ci_high=0.17)
    with pytest.raises(ValueError):
        db.add_metric(conn, "answer", 0.149, ci_low=0.2, ci_high=0.1)


def test_a_metric_with_an_interval_is_kept_whole(conn):
    db.add_metric(conn, "answer", 0.149, n=1259, ci_low=0.13, ci_high=0.17)
    row = db.metrics(conn, "answer")[0]
    assert (row["value"], row["n"], row["ci_low"], row["ci_high"]) == (0.149, 1259, 0.13, 0.17)


def test_events_are_append_only(conn):
    first = db.add_event(conn, "finding", "pricing", {"rows": 6})
    second = db.add_event(conn, "finding", "pricing", {"rows": 6})
    assert second > first
    assert len(db.events(conn)) == 2
    assert [row["id"] for row in db.events(conn, since=first)] == [second]


def test_the_goal_is_meta_and_round_trips(conn):
    db.set_meta(conn, "goal", "train a CPU-only model")
    assert db.get_meta(conn, "goal") == "train a CPU-only model"
    db.set_meta(conn, "goal", "train a CPU-only model, 50M")
    assert db.get_meta(conn, "goal") == "train a CPU-only model, 50M"
    assert db.summary(conn)["goal"] == "train a CPU-only model, 50M"


def test_the_same_file_opened_twice_sees_the_same_rows(tmp_path):
    """Two processes, one file: the write from the first is visible to the second."""
    path = str(tmp_path / "shared.db")
    writer = db.init(path)
    db.add_note(writer, "n", "written by one process", "body")
    writer.close()

    reader = db.connect(path)
    assert db.count(reader, "notes") == 1
    reader.close()
