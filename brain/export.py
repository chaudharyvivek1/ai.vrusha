"""Snapshot the store to plain JSON, so the hour can be committed and read.

The database is a working file and `*.db` is in `.gitignore`, which is correct: a
committed database is a committed corpus that grows by megabytes in history. What
*is* committed is this snapshot — small, diffable, and readable by the next hour
without SQLite.

Two jobs, and they are different:

- `snapshot()` writes JSON for a machine: `state.json`, `tasks.json`, `notes.json`,
  `metrics.json`, `cycles.json`, `events.json`.
- `write_handoff()` writes `HANDOFF.md` for a person: the same state as prose,
  which is what makes the Drive folder worth opening.
"""
from __future__ import annotations

import json
import os
import sqlite3
from typing import Any, Dict, List

from . import cycle, db, queue

#: The files a snapshot writes, in the order a reader wants them.
FILES = ("state.json", "tasks.json", "notes.json", "metrics.json", "cycles.json",
         "events.json", "HANDOFF.md")


def _write(path: str, text: str) -> None:
    """Write atomically: a half-written state file is worse than a stale one."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(tmp, path)


def _dump(payload: Any) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False, default=str) + "\n"


def snapshot(conn: sqlite3.Connection, out_dir: str) -> Dict[str, str]:
    """Write the JSON files and return their paths."""
    os.makedirs(out_dir, exist_ok=True)
    written: Dict[str, str] = {}

    payloads: Dict[str, Any] = {
        "state.json": db.summary(conn),
        "tasks.json": {"tasks": queue.list_tasks(conn, limit=500),
                       "counts": queue.stats(conn)},
        "notes.json": {"notes": [dict(row) for row in db.notes(conn, limit=200)]},
        "metrics.json": {"metrics": [dict(row) for row in db.metrics(conn, limit=200)]},
        "cycles.json": {"cycles": cycle.history(conn, limit=100)},
        "events.json": {"events": [dict(row) for row in db.events(conn, limit=500)]},
    }
    for name, payload in payloads.items():
        path = os.path.join(out_dir, name)
        _write(path, _dump(payload))
        written[name] = path
    return written


def write_handoff(conn: sqlite3.Connection, path: str) -> str:
    """Write `HANDOFF.md` — the file the next hour reads first."""
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    _write(path, cycle.render_handoff(cycle.handoff(conn)))
    return path


def main(argv: List[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="brain.export",
                                     description="Snapshot the brain to JSON.")
    parser.add_argument("--db", default=None)
    parser.add_argument("--dir", required=True)
    args = parser.parse_args(argv)
    conn = db.init(args.db)
    try:
        written = snapshot(conn, args.dir)
        written["HANDOFF.md"] = write_handoff(conn, os.path.join(args.dir, "HANDOFF.md"))
    finally:
        conn.close()
    for name in FILES:
        if name in written:
            print(f"{name}\t{written[name]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
