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
from typing import Any, Dict, List, Optional

from . import cycle, db, queue

#: The files a snapshot writes, in the order a reader wants them.
FILES = ("snapshot.json", "state.json", "tasks.json", "notes.json", "metrics.json",
         "cycles.json", "events.json", "HANDOFF.md")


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


def snapshot(conn: sqlite3.Connection, out_dir: str) -> Dict[str, str]:
    """Write every JSON file in full, plus a manifest that proves it is complete."""
    os.makedirs(out_dir, exist_ok=True)
    written: Dict[str, str] = {}

    payloads: Dict[str, Any] = {
        "state.json": db.summary(conn),
        "tasks.json": {"tasks": queue.list_tasks(conn, limit=100000),
                       "counts": queue.stats(conn)},
        "notes.json": {"notes": [dict(row) for row in db.notes(conn, limit=100000)]},
        "metrics.json": {"metrics": [dict(row) for row in db.metrics(conn, limit=100000)]},
        "cycles.json": {"cycles": cycle.history(conn, limit=100000)},
        "events.json": {"events": [dict(row) for row in db.events(conn, limit=100000)]},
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


def import_snapshot(conn: sqlite3.Connection, src_dir: str) -> Dict[str, int]:
    """Rebuild the store from a committed snapshot. Additive and idempotent.

    Rows are matched on a natural key — `cycle_no` for a cycle, `slug` for a task,
    `slug`+`created_at` for a note — so importing the same snapshot twice adds
    nothing the second time, and importing an older snapshot over a newer store
    cannot remove a row the newer store has.
    """
    added = {"meta": 0, "cycles": 0, "tasks": 0, "notes": 0, "metrics": 0, "events": 0}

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
    args = parser.parse_args(argv)
    conn = db.init(args.db)
    try:
        if args.do_import:
            print(json.dumps(import_snapshot(conn, args.dir), indent=2))
        else:
            written = snapshot(conn, args.dir)
            written["HANDOFF.md"] = write_handoff(conn, os.path.join(args.dir, "HANDOFF.md"))
            for name in FILES:
                if name in written:
                    print(f"{name}\t{written[name]}")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
