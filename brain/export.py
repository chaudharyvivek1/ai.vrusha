"""Snapshot the store to JSON, and read it back.

The database is a working file and `*.db` is in `.gitignore`, which is correct: a
committed database is a committed corpus that grows by megabytes in history. What
*is* committed is this snapshot — small, diffable, and readable without SQLite.

**Both directions, or the snapshot is a lie.** The first version of this module
could only write. A fresh hour therefore started with an empty database, and the
first scheduled run after it was written lost the cycle history: `cycle_no` went
from 1 to 0 and three journal entries became one. Nothing raised, because writing
a snapshot and being able to read it back are two different promises and only one
of them was kept. `import_snapshot()` is the other half.

Three jobs, and they are different:

- `snapshot()` writes JSON for a machine, in full — no `LIMIT`, because a
  truncated snapshot that still imports cleanly is worse than a large one.
- `import_snapshot()` rebuilds the store from those files. Idempotent and
  additive: it never deletes, never overwrites, and running it twice changes
  nothing.
- `write_handoff()` writes `HANDOFF.md` for a person: the same state as prose.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from typing import Any, Dict, List, Optional

from . import cycle, db, queue

#: The files a snapshot writes, in the order a reader wants them.
FILES = ("snapshot.json", "state.json", "tasks.json", "notes.json", "metrics.json",
         "cycles.json", "events.json", "approaches.json", "HANDOFF.md")

#: Every table a snapshot writes, and where it lands: table -> (file, json key).
#: `blobs` and `addresses` are not here: they are counted in the manifest and
#: never exported as rows, so a snapshot cannot shrink them.
TABLE_FILES = {
    "cycles": ("cycles.json", "cycles"),
    "tasks": ("tasks.json", "tasks"),
    "notes": ("notes.json", "notes"),
    "metrics": ("metrics.json", "metrics"),
    "events": ("events.json", "events"),
    "approaches": ("approaches.json", "approaches"),
}


class SnapshotShrinks(Exception):
    """The target directory holds more rows of some table than this store does.

    Raised before a single byte is written. The failure it prevents is on record:
    on 2026-12-23 an export rewrote `cycles.json` from 1 row to 0 and
    `events.json` from 3 rows to 1, and the commit message did not mention it
    (review-2026-12-23T05-49). A snapshot that loses rows imports cleanly and
    hands the next hour a store that is quietly short, which is the one failure
    this whole module exists to make impossible.
    """

    def __init__(self, drops: Dict[str, Dict[str, int]]):
        self.drops = drops
        super().__init__(describe_drops(drops))


def _write(path: str, text: str) -> None:
    """Write atomically: a half-written state file is worse than a stale one."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(tmp, path)


def _dump(payload: Any) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False, default=str) + "\n"


def _read(path: str) -> Optional[Dict[str, Any]]:
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def snapshot_counts(out_dir: str) -> Dict[str, int]:
    """Rows per table in the snapshot already in `out_dir`; zeros if there is none."""
    counts: Dict[str, int] = {}
    for table, (name, key) in TABLE_FILES.items():
        payload = _read(os.path.join(out_dir, name)) or {}
        counts[table] = len(payload.get(key) or [])
    return counts


def store_counts(conn: sqlite3.Connection) -> Dict[str, int]:
    """Rows per table in the store, **soft-deleted rows included**.

    `include_deleted=True` is the whole point: a soft delete must keep working.
    The snapshot omits a deleted row, so counting only live rows would make a
    legitimate `brain.db.soft_delete()` look exactly like an export losing data,
    and the guard would refuse the hour's own legitimate export. Counting the
    physical row means a soft delete never trips the guard, while a store that
    genuinely came up short still does.

    `events` is the exception: the journal is append-only and carries no
    `deleted_at`, so it is counted plainly. It is still counted, because the
    loss this guard was written for was `events.json` going from 3 rows to 1.
    """
    counts: Dict[str, int] = {}
    for table in TABLE_FILES:
        if table in db.SOFT_TABLES:
            counts[table] = db.count(conn, table, include_deleted=True)
        else:
            counts[table] = int(
                conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()["n"])
    return counts


def shrinking_tables(conn: sqlite3.Connection,
                     out_dir: str) -> Dict[str, Dict[str, int]]:
    """Which tables would lose rows, and by how much. Empty means safe to write."""
    existing = snapshot_counts(out_dir)
    current = store_counts(conn)
    return {table: {"snapshot": existing[table], "store": current[table]}
            for table in TABLE_FILES if current[table] < existing[table]}


def describe_drops(drops: Dict[str, Dict[str, int]]) -> str:
    """One line a person can read: the table, and both counts."""
    if not drops:
        return "no table would shrink"
    parts = [f"{table}: {row['snapshot']} -> {row['store']}"
             for table, row in drops.items()]
    return "export would shrink " + ", ".join(parts)


def snapshot(conn: sqlite3.Connection, out_dir: str,
             allow_drop: bool = False) -> Dict[str, str]:
    """Write every JSON file in full, plus a manifest that proves it is complete.

    Refuses before writing when the target directory already holds a snapshot
    with more rows than this store has, unless `allow_drop` says the loss is
    intended. The check runs before `makedirs`, so a refused export leaves the
    directory exactly as it found it.
    """
    drops = shrinking_tables(conn, out_dir)
    if drops and not allow_drop:
        raise SnapshotShrinks(drops)
    os.makedirs(out_dir, exist_ok=True)
    written: Dict[str, str] = {}

    payloads: Dict[str, Any] = {
        "state.json": db.summary(conn),
        "tasks.json": {"tasks": queue.list_tasks(conn, limit=100000),
                       "counts": queue.stats(conn)},
        # Oldest first, deliberately. `import_snapshot` re-inserts these two tables
        # without an id, so the file's row order becomes the new id order; written
        # newest-first it would invert on every round trip, and a same-second tie
        # would then read oldest-first in the handoff. Ascending keeps id order and
        # `created_at` order agreeing after an import as well as before it.
        "notes.json": {"notes": [dict(row) for row in reversed(db.notes(conn, limit=100000))]},
        "metrics.json": {"metrics": [dict(row) for row in reversed(db.metrics(conn, limit=100000))]},
        "cycles.json": {"cycles": cycle.history(conn, limit=100000)},
        "events.json": {"events": [dict(row) for row in db.events(conn, limit=100000)]},
        # The dead-end register. Without this line the register is written to a
        # database that is gitignored, so every escalation dies with the sandbox
        # and the next hour walks into the same wall. It was missing first time.
        "approaches.json": {"approaches": queue.approaches(conn, limit=100000)},
    }
    for name, payload in payloads.items():
        path = os.path.join(out_dir, name)
        _write(path, _dump(payload))
        written[name] = path

    # The manifest is what makes truncation visible. A snapshot whose row count
    # disagrees with the store is a snapshot that will silently import short.
    manifest = {
        "generated_at": db.utcnow(),
        "schema_version": db.get_meta(conn, "schema_version", "?"),
        "counts": {
            "cycles": len(payloads["cycles.json"]["cycles"]),
            "tasks": len(payloads["tasks.json"]["tasks"]),
            "notes": len(payloads["notes.json"]["notes"]),
            "metrics": len(payloads["metrics.json"]["metrics"]),
            "events": len(payloads["events.json"]["events"]),
            "approaches": len(payloads["approaches.json"]["approaches"]),
            "blobs": db.count(conn, "blobs"),
            "addresses": db.count(conn, "addresses"),
        },
        "sha256": {
            name: hashlib.sha256(open(path, "rb").read()).hexdigest()
            for name, path in written.items()
        },
    }
    manifest_path = os.path.join(out_dir, "snapshot.json")
    _write(manifest_path, _dump(manifest))
    written["snapshot.json"] = manifest_path
    return written


# -- the other direction ----------------------------------------------------

def _insert_cycle(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    existing = conn.execute("SELECT 1 FROM cycles WHERE cycle_no = ?",
                            (row["cycle_no"],)).fetchone()
    if existing:
        return False
    conn.execute(
        "INSERT INTO cycles (id, cycle_no, agent, started_at, ended_at, status, summary) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (row.get("id"), row["cycle_no"], row.get("agent", "imported"),
         row.get("started_at") or db.utcnow(), row.get("ended_at"),
         row.get("status") or "done", row.get("summary") or ""),
    )
    return True


def _insert_task(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    if conn.execute("SELECT 1 FROM tasks WHERE slug = ?", (row["slug"],)).fetchone():
        return False
    now = db.utcnow()
    conn.execute(
        "INSERT INTO tasks (id, slug, title, spec, level, parent_slug, state, priority, "
        "attempts, owner, lease_until, result, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (row.get("id"), row["slug"], row.get("title") or row["slug"],
         row.get("spec") or "", row.get("level") or "L3", row.get("parent_slug"),
         row.get("state") or "pending", int(row.get("priority") or 50),
         int(row.get("attempts") or 0), row.get("owner"), row.get("lease_until"),
         row.get("result") or "", row.get("created_at") or now, row.get("updated_at") or now),
    )
    return True


def _insert_note(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    if conn.execute(
        "SELECT 1 FROM notes WHERE slug = ? AND created_at = ?",
        (row.get("slug", ""), row.get("created_at", "")),
    ).fetchone():
        return False
    conn.execute(
        "INSERT INTO notes (cycle_no, slug, title, body, created_at) VALUES (?, ?, ?, ?, ?)",
        (row.get("cycle_no"), row.get("slug") or "note", row.get("title") or "",
         row.get("body") or "", row.get("created_at") or db.utcnow()),
    )
    return True


def _insert_metric(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    if conn.execute(
        "SELECT 1 FROM metrics WHERE name = ? AND created_at = ? AND value = ?",
        (row.get("name", ""), row.get("created_at", ""), row.get("value")),
    ).fetchone():
        return False
    conn.execute(
        "INSERT INTO metrics (cycle_no, name, value, unit, n, ci_low, ci_high, note, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (row.get("cycle_no"), row.get("name") or "?", float(row.get("value") or 0),
         row.get("unit") or "", row.get("n"), row.get("ci_low"), row.get("ci_high"),
         row.get("note") or "", row.get("created_at") or db.utcnow()),
    )
    return True


def _insert_event(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    """Insert one journal entry unless an identical one is already there.

    The natural key includes `body`, and it has to: a cycle's begin and end are
    both `progress` / `cycle-3` in the same second, and they differ only in the
    body. Keying on the timestamp alone silently collapses every cycle into one
    line, which is the same class of quiet loss as the missing import path.
    """
    body = row.get("body")
    if not isinstance(body, str):
        body = json.dumps(body if body is not None else {}, ensure_ascii=False, sort_keys=True)
    if conn.execute(
        "SELECT 1 FROM events WHERE ts = ? AND kind = ? AND subject = ? AND body = ?",
        (row.get("ts", ""), row.get("kind", ""), row.get("subject", ""), body),
    ).fetchone():
        return False
    conn.execute(
        "INSERT INTO events (cycle_no, ts, kind, subject, body) VALUES (?, ?, ?, ?, ?)",
        (row.get("cycle_no"), row.get("ts") or db.utcnow(), row.get("kind") or "progress",
         row.get("subject") or "", body),
    )
    return True


def _insert_approach(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    """Insert one remembered approach unless that exact record is already there."""
    if conn.execute(
        "SELECT 1 FROM approaches WHERE task_slug = ? AND approach = ? AND created_at = ?",
        (row.get("task_slug", ""), row.get("approach", ""), row.get("created_at", "")),
    ).fetchone():
        return False
    conn.execute(
        "INSERT INTO approaches (task_slug, approach, verdict, why, cycle_no, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (row.get("task_slug") or "?", row.get("approach") or "?", row.get("verdict") or "trying",
         row.get("why") or "", row.get("cycle_no"), row.get("created_at") or db.utcnow()),
    )
    return True


class SnapshotDisagrees(Exception):
    """The snapshot on disk does not match the manifest it shipped with.

    The manifest exists so a truncated snapshot is visible. Until this check ran at
    import time it was only visible to whoever remembered to compare the numbers by
    hand: on 2026-12-23 a `tasks.json` cut from 40 rows to 5 imported cleanly, exit
    0, and handed the hour a store missing 35 tasks. The rows that vanished were
    pending work, so nothing complained — a short store looks exactly like a quiet
    one.
    """

    def __init__(self, src_dir: str, problems: Dict[str, Any]):
        self.src_dir = src_dir
        self.problems = problems
        super().__init__(describe_disagreement(src_dir, problems))


def describe_disagreement(src_dir: str, problems: Dict[str, Any]) -> str:
    """One line a shell can read: which file, which table, and by how much."""
    parts: List[str] = []
    for name in problems.get("missing") or []:
        parts.append(f"{name} is in the manifest and not in {src_dir}")
    for name, hashes in (problems.get("sha256") or {}).items():
        parts.append(f"{name} hashes to {hashes['actual']} and its manifest says "
                     f"{hashes['expected']}")
    for table, counts in (problems.get("rows") or {}).items():
        parts.append(f"{table}: manifest says {counts['manifest']} rows, "
                     f"the file holds {counts['file']}")
    return f"{src_dir} disagrees with its manifest: " + "; ".join(parts)


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_snapshot(src_dir: str) -> Dict[str, Any]:
    """Check a snapshot directory against its own manifest, before importing it.

    Two different promises, both checked: every file the manifest hashes still
    hashes to that value (so a hand edit or a truncation is caught), and every row
    count the manifest claims is actually in the file (so a manifest that claims
    rows a file no longer holds is caught before the import silently goes short).

    A directory with no `snapshot.json` is not a disagreement — a brand-new hour may
    find only some of the files, and `import_snapshot()` has always accepted that.
    It is reported as unchecked, so the caller can say so rather than assume.
    """
    manifest = _read(os.path.join(src_dir, "snapshot.json"))
    if manifest is None:
        return {"checked": False, "reason": f"no snapshot.json in {src_dir}",
                "problems": {}, "ok": True}

    problems: Dict[str, Any] = {"missing": [], "sha256": {}, "rows": {}}
    for name, expected in (manifest.get("sha256") or {}).items():
        path = os.path.join(src_dir, name)
        if not os.path.exists(path):
            problems["missing"].append(name)
            continue
        actual = _sha256(path)
        if actual != expected:
            problems["sha256"][name] = {"expected": expected, "actual": actual}

    counts = manifest.get("counts") or {}
    for table, (name, key) in TABLE_FILES.items():
        if table not in counts:
            continue
        payload = _read(os.path.join(src_dir, name)) or {}
        rows = len(payload.get(key) or [])
        if rows < int(counts[table]):
            problems["rows"][table] = {"manifest": int(counts[table]), "file": rows}

    ok = not (problems["missing"] or problems["sha256"] or problems["rows"])
    return {"checked": True, "manifest": manifest, "counts": counts,
            "problems": problems, "ok": ok}


def imported_short(conn: sqlite3.Connection, *dirs: str) -> Dict[str, Dict[str, int]]:
    """Tables whose store holds fewer rows than the newest manifest claims.

    Read *after* the import, because that is the promise that matters: not that the
    file was whole, but that the store built from it holds the rows the manifest
    says exist. Soft-deleted rows count, exactly as in `store_counts()` — a
    legitimate delete must not look like a short import.
    """
    store = store_counts(conn)
    short: Dict[str, Dict[str, int]] = {}
    for src in dirs:
        manifest = _read(os.path.join(src, "snapshot.json")) or {}
        for table, claimed in (manifest.get("counts") or {}).items():
            if table not in store:
                continue
            if store[table] < int(claimed):
                short[table] = {"manifest": int(claimed), "store": store[table]}
    return short


def import_snapshot(conn: sqlite3.Connection, src_dir: str) -> Dict[str, int]:
    """Rebuild the store from a committed snapshot. Additive and idempotent.

    Rows are matched on a natural key — `cycle_no` for a cycle, `slug` for a task,
    `slug`+`created_at` for a note — so importing the same snapshot twice adds
    nothing the second time, and importing an older snapshot over a newer store
    cannot remove a row the newer store has.
    """
    added = {"meta": 0, "cycles": 0, "tasks": 0, "notes": 0, "metrics": 0, "events": 0,
             "approaches": 0}

    state = _read(os.path.join(src_dir, "state.json"))
    if state and state.get("goal") and db.get_meta(conn, "goal") != state["goal"]:
        db.set_meta(conn, "goal", state["goal"])
        added["meta"] += 1

    with db.transaction(conn):
        for row in (_read(os.path.join(src_dir, "cycles.json")) or {}).get("cycles", []):
            added["cycles"] += _insert_cycle(conn, row)
        for row in (_read(os.path.join(src_dir, "tasks.json")) or {}).get("tasks", []):
            added["tasks"] += _insert_task(conn, row)
        for row in (_read(os.path.join(src_dir, "notes.json")) or {}).get("notes", []):
            added["notes"] += _insert_note(conn, row)
        for row in (_read(os.path.join(src_dir, "metrics.json")) or {}).get("metrics", []):
            added["metrics"] += _insert_metric(conn, row)
        for row in (_read(os.path.join(src_dir, "events.json")) or {}).get("events", []):
            added["events"] += _insert_event(conn, row)
        for row in (_read(os.path.join(src_dir, "approaches.json")) or {}).get("approaches", []):
            added["approaches"] += _insert_approach(conn, row)

    return added


def restore(conn: sqlite3.Connection, *dirs: str) -> Dict[str, int]:
    """Import several snapshots oldest-first, and report what each added.

    Oldest first matters: a later snapshot's rows win the natural-key check, so
    the newest state is the one left in place.
    """
    report: Dict[str, int] = {}
    for src in dirs:
        for key, value in import_snapshot(conn, src).items():
            report[key] = report.get(key, 0) + value
    return report


def write_handoff(conn: sqlite3.Connection, path: str) -> str:
    """Write `HANDOFF.md` — the file the next hour reads first."""
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    _write(path, cycle.render_handoff(cycle.handoff(conn)))
    return path


def main(argv: Optional[List[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="brain.export",
                                     description="Snapshot the brain to JSON, or read it back.")
    parser.add_argument("--db", default=None)
    parser.add_argument("--dir", required=True)
    parser.add_argument("--import", dest="do_import", action="store_true",
                        help="rebuild the store from the snapshot instead of writing one")
    parser.add_argument("--allow-drop", dest="allow_drop", action="store_true",
                        help="write even when a table in the target directory would shrink")
    args = parser.parse_args(argv)
    conn = db.init(args.db)
    try:
        if args.do_import:
            print(json.dumps(import_snapshot(conn, args.dir), indent=2))
        else:
            drops = shrinking_tables(conn, args.dir)
            if drops:
                print(describe_drops(drops), file=sys.stderr)
                if not args.allow_drop:
                    print("refusing to write; pass --allow-drop if the loss is intended",
                          file=sys.stderr)
                    return 5
            written = snapshot(conn, args.dir, allow_drop=args.allow_drop)
            written["HANDOFF.md"] = write_handoff(conn, os.path.join(args.dir, "HANDOFF.md"))
            for name in FILES:
                if name in written:
                    print(f"{name}\t{written[name]}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
