"""The hour: one cycle, its record, and the handoff the next hour reads.

A cycle is one agent's run. It exists for one reason: an agent that starts with an
empty context must be able to answer *where are we* in a single call, and the
answer must come from the store rather than from a conversation that has ended.

`handoff()` builds that answer. It is deliberately small — the last few cycles, the
open tasks, the newest notes, the recent numbers — because a bundle that does not
fit in a context window is a bundle nobody reads, and the point is to be read.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional

from . import db, queue

#: How much history the handoff carries. Three cycles is one hour of triage plus
#: the two before it, which is enough to see a repeated failure and not enough to
#: fill a window.
DEFAULT_CYCLES = 3
DEFAULT_NOTES = 5
DEFAULT_METRICS = 8


class CycleExists(ValueError):
    """Raised when a `cycle_no` is already in the store.

    Two clones with two databases each computed `max + 1` and each wrote cycle 2;
    the import merged them by `cycle_no`, so one of the two hours vanished without
    an error. `cycle_no` is the store's identity for an hour, so reusing one is
    refused loudly instead of silently overwriting the other clone's record.
    """


def begin(conn: sqlite3.Connection, agent: str,
          cycle_no: Optional[int] = None) -> Dict[str, Any]:
    """Open a cycle and return it. `cycle_no` is dense: max + 1, never reused.

    A number that already exists is refused with `CycleExists` — whether it was
    asked for explicitly or arrived from a race between two writers. The check and
    the insert are one `BEGIN IMMEDIATE` transaction, so the only way to lose the
    race is to lose it to the database, which raises instead of reusing the row.

    Opening a cycle also fills the working set: anything waiting in `backlog` is
    promoted to `pending` in priority order, up to `queue.WIP_CAP`. Without that
    the backlog becomes a second queue nobody drains, which is a tidier way of
    losing work.
    """
    promoted = queue.promote(conn)
    with db.transaction(conn):
        if cycle_no is None:
            cycle_no = int(
                conn.execute(
                    "SELECT COALESCE(MAX(cycle_no), 0) + 1 AS n FROM cycles").fetchone()["n"]
            )
        cycle_no = int(cycle_no)
        if conn.execute("SELECT 1 FROM cycles WHERE cycle_no = ?", (cycle_no,)).fetchone():
            raise CycleExists(
                f"cycle {cycle_no} already exists in this store; "
                f"a cycle number is never reused"
            )
        try:
            conn.execute(
                "INSERT INTO cycles (cycle_no, agent, started_at, status) "
                "VALUES (?, ?, ?, 'running')",
                (cycle_no, agent, db.utcnow()),
            )
        except sqlite3.IntegrityError as exc:
            raise CycleExists(
                f"cycle {cycle_no} already exists in this store; "
                f"a cycle number is never reused"
            ) from exc
    db.add_event(conn, kind="progress", subject=f"cycle-{cycle_no}",
                 body={"agent": agent, "event": "begin", "promoted": promoted},
                 cycle_no=cycle_no)
    return current(conn)  # type: ignore[return-value]


def end(conn: sqlite3.Connection, cycle_no: int, status: str = "done",
        summary: str = "") -> Dict[str, Any]:
    """Close a cycle. `done`, `failed` or `abandoned` — never left running."""
    if status not in ("done", "failed", "abandoned"):
        raise ValueError(f"cannot end a cycle as {status!r}")
    with db.transaction(conn):
        conn.execute(
            "UPDATE cycles SET ended_at = ?, status = ?, summary = ? WHERE cycle_no = ?",
            (db.utcnow(), status, summary, cycle_no),
        )
    db.add_event(conn, kind="progress", subject=f"cycle-{cycle_no}",
                 body={"event": "end", "status": status, "summary": summary},
                 cycle_no=cycle_no)
    return current(conn)  # type: ignore[return-value]


def current(conn: sqlite3.Connection) -> Optional[Dict[str, Any]]:
    row = conn.execute(
        "SELECT * FROM cycles WHERE deleted_at IS NULL ORDER BY cycle_no DESC LIMIT 1"
    ).fetchone()
    return dict(row) if row else None


def history(conn: sqlite3.Connection, limit: int = DEFAULT_CYCLES) -> List[Dict[str, Any]]:
    rows = conn.execute(
        "SELECT * FROM cycles WHERE deleted_at IS NULL ORDER BY cycle_no DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(row) for row in rows]


@contextmanager
def run(conn: sqlite3.Connection, agent: str, summary: str = "") -> Iterator[Dict[str, Any]]:
    """A cycle that always ends in a state.

    An exception marks the cycle `failed` and re-raises; a clean exit marks it
    `done`, carrying `summary` when the caller passed one. The one outcome this
    prevents is a cycle that says `running` forever, which is what a crashed run
    looks like to the next hour.
    """
    cycle_row = begin(conn, agent)
    try:
        yield cycle_row
    except BaseException as exc:
        end(conn, cycle_row["cycle_no"], status="failed", summary=f"{type(exc).__name__}: {exc}")
        raise
    else:
        end(conn, cycle_row["cycle_no"], status="done", summary=summary)


def handoff(conn: sqlite3.Connection, cycles: int = DEFAULT_CYCLES,
            notes: int = DEFAULT_NOTES, metrics: int = DEFAULT_METRICS) -> Dict[str, Any]:
    """Everything the next hour needs, in one dict.

    Reads only. Calling it twice changes nothing, which is what makes it safe for
    an agent to call before it knows what it is doing.
    """
    recent_events = [
        {
            "id": int(row["id"]),
            "cycle_no": row["cycle_no"],
            "ts": row["ts"],
            "kind": row["kind"],
            "subject": row["subject"],
        }
        for row in conn.execute(
            "SELECT id, cycle_no, ts, kind, subject FROM events ORDER BY id DESC LIMIT 25"
        ).fetchall()
    ]
    nxt = queue.next_pending(conn)
    return {
        "generated_at": db.utcnow(),
        "state": db.summary(conn),
        "cycles": history(conn, cycles),
        "open_tasks": [task for task in queue.list_tasks(conn, limit=50)
                       if task["state"] in ("pending", "active", "blocked")],
        "next_task": nxt,
        # What the next hour must NOT try again. Read before choosing an approach.
        "tried": queue.dead_ends(conn, nxt["slug"]) if nxt else [],
        # A blocked task is a decision the loop owes itself: escalate it, fail it,
        # or say why it must wait. It must never sit here for a week.
        "blocked": [task for task in queue.list_tasks(conn, "blocked", limit=50)],
        "backlog": queue.stats(conn).get("backlog", 0),
        "notes": [
            {
                "slug": row["slug"],
                "title": row["title"],
                "body": row["body"],
                "cycle_no": row["cycle_no"],
                "created_at": row["created_at"],
            }
            for row in db.notes(conn, notes)
        ],
        "metrics": [dict(row) for row in db.metrics(conn, limit=metrics)],
        "events": recent_events,
        "task_counts": queue.stats(conn),
    }


def render_handoff(bundle: Dict[str, Any]) -> str:
    """The same bundle as markdown — what a person reads in the Drive folder."""
    state = bundle["state"]
    lines: List[str] = []
    add = lines.append

    add(f"# Handoff — {bundle['generated_at']}")
    add("")
    if state.get("goal"):
        add(f"**Goal.** {state['goal']}")
        add("")
    add("| | |")
    add("|---|---|")
    add(f"| last cycle | {state['cycle_no']} |")
    add(f"| open tasks | {state['tasks_open']} |")
    add(f"| done | {state['tasks_done']} |")
    add(f"| failed | {state['tasks_failed']} |")
    add(f"| notes | {state['notes']} |")
    add(f"| blobs / addresses | {state['blobs']} / {state['addresses']} |")
    add("")

    add("## What the last hours did")
    add("")
    if not bundle["cycles"]:
        add("_No cycle has run yet._")
    for cycle in bundle["cycles"]:
        summary = cycle["summary"] or "(no summary)"
        add(f"- **cycle {cycle['cycle_no']}** · {cycle['status']} · {cycle['agent']} — {summary}")
    add("")

    add("## Next task")
    add("")
    nxt = bundle["next_task"]
    if nxt is None:
        add("_The queue is empty. Add a task before doing anything else._")
    else:
        add(f"- `{nxt['slug']}` — {nxt['title']} (priority {nxt['priority']}, "
            f"{nxt['attempts']} attempt(s))")
        if nxt["spec"]:
            add("")
            add(nxt["spec"])
    add("")

    if bundle.get("tried"):
        add("### Already tried on this task — do not repeat")
        add("")
        for dead_end in bundle["tried"]:
            add(f"- {dead_end}")
        add("")
        add("Pick a different approach, or escalate again with the reason. Repeating one of")
        add("these is the same failure twice, and the hour spent on it is gone.")
        add("")

    open_tasks = [task for task in bundle["open_tasks"] if nxt is None or task["slug"] != nxt["slug"]]
    if bundle.get("blocked"):
        add("## Blocked — decide one of these this hour")
        add("")
        add("A blocked task is a decision owed. Escalate it with a different way, fail it")
        add("with the list of what you ruled out, or say in a note why it must wait. What it")
        add("must not do is sit here for a week.")
        add("")
        for task in bundle["blocked"]:
            add(f"- `{task['slug']}` — {task['title']}")
            if task["result"]:
                add(f"  - why: {task['result']}")
        add("")

    if bundle.get("backlog"):
        add(f"_{bundle['backlog']} more task(s) in the backlog, promoted automatically as")
        add("the working set frees. They are not lost and they are not urgent._")
        add("")

    if open_tasks:
        add("## Still open")
        add("")
        for task in open_tasks:
            add(f"- `{task['slug']}` · {task['state']} · {task['title']}")
        add("")

    if bundle["notes"]:
        add("## Newest notes")
        add("")
        for note in bundle["notes"]:
            add(f"### {note['title']}  ·  cycle {note['cycle_no']}")
            add("")
            add(note["body"].strip())
            add("")

    if bundle["metrics"]:
        add("## Recent numbers")
        add("")
        add("| metric | value | n | 95% interval |")
        add("|---|---|---|---|")
        for metric in bundle["metrics"]:
            interval = ""
            if metric["ci_low"] is not None and metric["ci_high"] is not None:
                interval = f"[{metric['ci_low']}, {metric['ci_high']}]"
            add(f"| {metric['name']} | {metric['value']} {metric['unit']}".rstrip()
                + f" | {metric['n'] if metric['n'] is not None else ''} | {interval} |")
        add("")

    return "\n".join(lines).rstrip() + "\n"


def handoff_json(conn: sqlite3.Connection, **kwargs: Any) -> str:
    return json.dumps(handoff(conn, **kwargs), indent=2, ensure_ascii=False, default=str)
