"""The brain's store: one SQLite file, no hard deletes, addresses reused.

This module owns the two properties the rest of `brain` relies on.

**Nothing is ever deleted.** `soft_delete()` writes a timestamp; the row stays,
`count()` can still see it, and `restore()` brings it back. There is deliberately
no `delete()` function to call by mistake.

**The same bytes are stored once.** `put_blob()` hashes the content and reuses the
row, so storing a document twice costs a counter increment, not a copy. An address
in `addresses` points at one of those hashes and is never silently re-pointed:
writing different bytes under an existing address raises `AddressConflict`.

Everything here is standard library. A CPU-only machine with no GPU and 2 GB of
RAM is the target, so there is no ORM, no migration framework and no service.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

#: Where the database lives when nothing else is said. `*.db` is already in
#: `.gitignore`, so the file never reaches the repository: the committed state is
#: the JSON snapshot in `export.py`, and this is the working store behind it.
DEFAULT_PATH = os.environ.get(
    "VRUSHA_BRAIN_DB",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "brain", "state", "brain.db"),
)

#: Tables whose rows carry `deleted_at`. Anything else in this schema is either a
#: journal (`events`) or a key/value pair (`meta`), and neither is deleted.
SOFT_TABLES: Tuple[str, ...] = ("cycles", "tasks", "notes", "blobs", "addresses", "metrics",
                                "approaches")


def utcnow() -> str:
    """A UTC timestamp in the one format this store writes: `...T...Z`."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def utc_in(seconds: int) -> str:
    """`utcnow()` moved forward — used for leases."""
    from datetime import timedelta

    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)) \
        .replace(microsecond=0).isoformat().replace("+00:00", "Z")


class AddressConflict(RuntimeError):
    """Raised when an address already points at different bytes."""


def connect(path: Optional[str] = None) -> sqlite3.Connection:
    """Open the store, creating the directory if it is missing.

    `isolation_level=None` puts the connection in autocommit mode, so a
    transaction is a `BEGIN IMMEDIATE` that this module writes out loud rather
    than a commit SQLite decided to issue on the caller's behalf.
    """
    target = path or DEFAULT_PATH
    parent = os.path.dirname(os.path.abspath(target))
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(target, timeout=30.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init(path: Optional[str] = None) -> sqlite3.Connection:
    """Create every table, and say which schema version wrote them."""
    conn = connect(path)
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        conn.executescript(handle.read())
    conn.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('schema_version', '1')")
    conn.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('created_at', ?)", (utcnow(),))
    return conn


@contextmanager
def transaction(conn: sqlite3.Connection):
    """A write transaction that rolls back on any exception.

    `BEGIN IMMEDIATE` takes the write lock at the start, so two agents claiming a
    task at the same instant queue up instead of one discovering the conflict
    halfway through.
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


# -- meta -------------------------------------------------------------------

def set_meta(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value)),
    )


def get_meta(conn: sqlite3.Connection, key: str, default: str = "") -> str:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


# -- soft delete ------------------------------------------------------------

def _check_table(table: str) -> str:
    if table not in SOFT_TABLES:
        raise ValueError(
            f"{table!r} is not a soft-delete table; known: {', '.join(SOFT_TABLES)}"
        )
    return table


def soft_delete(conn: sqlite3.Connection, table: str, where: str, params: Sequence[Any] = ()) -> int:
    """Mark rows deleted. Returns how many were still alive."""
    _check_table(table)
    cursor = conn.execute(
        f"UPDATE {table} SET deleted_at = ? WHERE deleted_at IS NULL AND ({where})",
        (utcnow(), *params),
    )
    return cursor.rowcount


def restore(conn: sqlite3.Connection, table: str, where: str, params: Sequence[Any] = ()) -> int:
    """Undo a soft delete. The row never left, so nothing has to be rebuilt."""
    _check_table(table)
    cursor = conn.execute(
        f"UPDATE {table} SET deleted_at = NULL WHERE deleted_at IS NOT NULL AND ({where})",
        tuple(params),
    )
    return cursor.rowcount


def count(conn: sqlite3.Connection, table: str, include_deleted: bool = False) -> int:
    _check_table(table)
    clause = "" if include_deleted else " WHERE deleted_at IS NULL"
    return int(conn.execute(f"SELECT COUNT(*) AS n FROM {table}{clause}").fetchone()["n"])


# -- content-addressed blobs ------------------------------------------------

def put_blob(conn: sqlite3.Connection, data: bytes, kind: str = "blob") -> str:
    """Store `data` once and return its SHA-256.

    The second write of identical bytes touches one row: `refs` goes up and a
    soft-deleted blob is brought back. That is the whole of the de-duplication
    rule, and it holds because the hash is the primary key.
    """
    sha = hashlib.sha256(data).hexdigest()
    with transaction(conn):
        row = conn.execute("SELECT sha256 FROM blobs WHERE sha256 = ?", (sha,)).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO blobs (sha256, bytes, kind, first_seen, refs) VALUES (?, ?, ?, ?, 1)",
                (sha, len(data), kind, utcnow()),
            )
        else:
            conn.execute(
                "UPDATE blobs SET refs = refs + 1, deleted_at = NULL WHERE sha256 = ?", (sha,)
            )
    return sha


def get_blob(conn: sqlite3.Connection, sha: str) -> Optional[sqlite3.Row]:
    return conn.execute("SELECT * FROM blobs WHERE sha256 = ?", (sha,)).fetchone()


def put_address(conn: sqlite3.Connection, addr: str, sha: str, kind: str = "blob",
                label: str = "") -> str:
    """Point `addr` at `sha`, reusing the address when it already agrees.

    Writing the same address twice with the same bytes is a no-op that returns
    the address. Writing it with *different* bytes raises `AddressConflict`: a
    citation that silently changed what it cites is worse than a failed write.
    """
    if not addr:
        raise ValueError("an address needs a name")
    if get_blob(conn, sha) is None:
        raise KeyError(f"no blob {sha[:12]} — call put_blob() first")
    with transaction(conn):
        row = conn.execute("SELECT sha256 FROM addresses WHERE addr = ?", (addr,)).fetchone()
        if row is not None:
            if row["sha256"] != sha:
                raise AddressConflict(
                    f"{addr} already points at {row['sha256'][:12]}, not {sha[:12]}"
                )
            conn.execute(
                "UPDATE addresses SET deleted_at = NULL, "
                "label = CASE WHEN ? = '' THEN label ELSE ? END WHERE addr = ?",
                (label, label, addr),
            )
            return addr
        conn.execute(
            "INSERT INTO addresses (addr, sha256, kind, label, created_at) VALUES (?, ?, ?, ?, ?)",
            (addr, sha, kind, label, utcnow()),
        )
    return addr


def get_address(conn: sqlite3.Connection, addr: str) -> Optional[sqlite3.Row]:
    return conn.execute(
        "SELECT a.addr, a.sha256, a.kind, a.label, a.created_at, b.bytes "
        "FROM addresses a JOIN blobs b ON b.sha256 = a.sha256 "
        "WHERE a.addr = ? AND a.deleted_at IS NULL",
        (addr,),
    ).fetchone()


def addresses_for(conn: sqlite3.Connection, sha: str) -> List[sqlite3.Row]:
    """Every name that resolves to the same bytes — what reuse looks like."""
    return conn.execute(
        "SELECT addr FROM addresses WHERE sha256 = ? AND deleted_at IS NULL ORDER BY addr",
        (sha,),
    ).fetchall()


# -- events ----------------------------------------------------------------

def add_event(conn: sqlite3.Connection, kind: str, subject: str = "", body: Any = None,
              cycle_no: Optional[int] = None) -> int:
    """Append to the journal. Never updated, never deleted."""
    import json

    payload = json.dumps(body if body is not None else {}, ensure_ascii=False, sort_keys=True)
    cursor = conn.execute(
        "INSERT INTO events (cycle_no, ts, kind, subject, body) VALUES (?, ?, ?, ?, ?)",
        (cycle_no, utcnow(), kind, subject, payload),
    )
    return int(cursor.lastrowid)


def events(conn: sqlite3.Connection, since: int = 0, kind: Optional[str] = None,
           limit: int = 100) -> List[sqlite3.Row]:
    if kind:
        return conn.execute(
            "SELECT * FROM events WHERE id > ? AND kind = ? ORDER BY id LIMIT ?",
            (since, kind, limit),
        ).fetchall()
    return conn.execute(
        "SELECT * FROM events WHERE id > ? ORDER BY id LIMIT ?", (since, limit)
    ).fetchall()


# -- notes -----------------------------------------------------------------

def add_note(conn: sqlite3.Connection, slug: str, title: str, body: str,
             cycle_no: Optional[int] = None) -> int:
    cursor = conn.execute(
        "INSERT INTO notes (cycle_no, slug, title, body, created_at) VALUES (?, ?, ?, ?, ?)",
        (cycle_no, slug, title, body, utcnow()),
    )
    return int(cursor.lastrowid)


def notes(conn: sqlite3.Connection, limit: int = 10) -> List[sqlite3.Row]:
    """Newest first by `created_at`, not by `id`.

    `id` is an insertion counter, and `export.import_snapshot` re-inserts notes
    without one, so a round trip through the snapshot renumbers every row. Ordering
    by `id` therefore made "newest" mean "whatever the last import wrote first":
    on 2026-12-23 an export moved cycle 7's suite metric from id 24 to id 1 and it
    fell out of the eight-row window the handoff renders. `created_at` is written
    by the store and survives the round trip; `id DESC` only breaks ties inside a
    timestamp that is stored to the second.
    """
    return conn.execute(
        "SELECT * FROM notes WHERE deleted_at IS NULL "
        "ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)
    ).fetchall()


# -- metrics ---------------------------------------------------------------

def add_metric(conn: sqlite3.Connection, name: str, value: float, unit: str = "",
               n: Optional[int] = None, ci_low: Optional[float] = None,
               ci_high: Optional[float] = None, note: str = "",
               cycle_no: Optional[int] = None) -> int:
    if (ci_low is None) != (ci_high is None):
        raise ValueError("an interval needs both ends, or neither")
    if ci_low is not None and ci_low > ci_high:
        raise ValueError(f"ci_low {ci_low} is above ci_high {ci_high}")
    cursor = conn.execute(
        "INSERT INTO metrics (cycle_no, name, value, unit, n, ci_low, ci_high, note, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (cycle_no, name, float(value), unit, n, ci_low, ci_high, note, utcnow()),
    )
    return int(cursor.lastrowid)


def metrics(conn: sqlite3.Connection, name: Optional[str] = None,
            limit: int = 50) -> List[sqlite3.Row]:
    # Same rule as `notes()`: `created_at DESC` first, because an import renumbers
    # `id` and a renumbering that reorders "recent numbers" is a memory that lies.
    if name:
        return conn.execute(
            "SELECT * FROM metrics WHERE name = ? AND deleted_at IS NULL "
            "ORDER BY created_at DESC, id DESC LIMIT ?",
            (name, limit),
        ).fetchall()
    return conn.execute(
        "SELECT * FROM metrics WHERE deleted_at IS NULL "
        "ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)
    ).fetchall()


def summary(conn: sqlite3.Connection) -> Dict[str, Any]:
    """The one-screen state of the store: what a fresh agent asks for first."""
    last = conn.execute(
        "SELECT * FROM cycles WHERE deleted_at IS NULL ORDER BY cycle_no DESC LIMIT 1"
    ).fetchone()
    open_tasks = int(conn.execute(
        "SELECT COUNT(*) AS n FROM tasks WHERE deleted_at IS NULL AND state IN ('pending','active')"
    ).fetchone()["n"])
    return {
        "schema_version": get_meta(conn, "schema_version", "?"),
        "goal": get_meta(conn, "goal", ""),
        "cycle_no": int(last["cycle_no"]) if last else 0,
        "last_cycle": dict(last) if last else None,
        "tasks_open": open_tasks,
        "tasks_done": int(conn.execute(
            "SELECT COUNT(*) AS n FROM tasks WHERE deleted_at IS NULL AND state = 'done'"
        ).fetchone()["n"]),
        "tasks_failed": int(conn.execute(
            "SELECT COUNT(*) AS n FROM tasks WHERE deleted_at IS NULL AND state = 'failed'"
        ).fetchone()["n"]),
        "notes": count(conn, "notes"),
        "blobs": count(conn, "blobs"),
        "addresses": count(conn, "addresses"),
        "events": int(conn.execute("SELECT COUNT(*) AS n FROM events").fetchone()["n"]),
        "generated_at": utcnow(),
    }
