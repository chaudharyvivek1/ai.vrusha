"""The task queue: one task per hour, claimed with a lease.

The problem this solves is specific. Every hour a *new* agent starts with no
memory. If two hours overlap, or a run dies halfway, a boolean `claimed` flag
would either double-run the task or strand it forever. A lease fixes both: the
claim expires on its own, and the next hour picks the task back up.

Three decisions worth stating:

**Priority, then age.** `priority DESC, id ASC` — an urgent task jumps the queue,
and among equals the oldest wins, so nothing starves.

**An expired lease is released, not deleted.** The claim is dropped back to
`pending` with `attempts` already incremented, so a task that keeps dying is
visible in `attempts` instead of looking untouched.

**`attempts` never resets.** A task that has failed five times is a design
problem, and the number is the evidence.
"""
from __future__ import annotations

import sqlite3
from typing import Any, Dict, List, Optional

from . import db

#: A task claimed but not finished inside this window is up for grabs again.
DEFAULT_LEASE_SECONDS = 3600

#: The closed set of task states. A reader filters on these, so free-form states
#: would make the filter useless.
#:
#: `backlog` is the state that stops the queue from diverging. Readers generate
#: findings faster than one builder hour can absorb them — about 2.3 an hour
#: against 1.0 closed — so without a bounded working set the pending list grows
#: by ~31 tasks a day and the milestone work is never reached. A new task lands in
#: `pending` while there is room under WIP_CAP and in `backlog` when there is not.
STATES = ("pending", "active", "done", "failed", "blocked", "backlog")

#: How many tasks may be claimable at once. Small on purpose: a working set of
#: twelve is what one hour an hour can actually finish, and everything beyond it is
#: a promise nobody keeps.
WIP_CAP = 12

#: The closed set of task levels — how much of the AI a task needs to exist for,
#: L1 the smallest. Closed like `STATES` and for the same reason: a field with no
#: reader and no validator drifts, and this one did. `brain/state/tasks.json` held
#: six of forty rows whose level was `2`, `3` or `m0` — the first two a bare digit
#: a caller typed without the `L`, the last a slug prefix pasted into the level
#: slot — because `--level` was stored as an unvalidated string.
LEVELS = ("L1", "L2", "L3", "L4")


def normalise_level(level: str) -> str:
    """Return `level` as one of `LEVELS`, or refuse it naming the value given.

    A bare digit is a `L` the caller did not type, so `2` means `L2` and is
    normalised. Nothing else is guessed: `m0` is a slug prefix, not a level, and
    picking L2 or L3 for it would be inventing a fact about the task. The repair
    of a row already holding one of those has to read that task's spec.
    """
    text = (level or "").strip()
    if text in LEVELS:
        return text
    if text in {"1", "2", "3", "4"}:
        return f"L{text}"
    raise ValueError(
        f"level {level!r} is not one of {', '.join(LEVELS)}; "
        f"a bare digit is normalised ('2' -> 'L2'), anything else is refused"
    )


def add_task(conn: sqlite3.Connection, slug: str, title: str, spec: str = "",
             level: str = "L3", parent_slug: Optional[str] = None,
             priority: int = 50) -> Dict[str, Any]:
    """Add a task, or return the existing one if the slug is taken.

    Idempotent on `slug` because the planner runs every hour and re-declaring a
    task it already declared must not create a second copy of it.
    """
    existing = get(conn, slug)
    if existing is not None:
        return existing
    if not 0 <= priority <= 100:
        raise ValueError(f"priority {priority} is outside 0..100")
    level = normalise_level(level)
    now = db.utcnow()
    # A bounded working set: land in `pending` while there is room, otherwise wait
    # in `backlog` where it is still recorded, still visible, and still ordered.
    state = "pending" if open_count(conn) < WIP_CAP else "backlog"
    conn.execute(
        "INSERT INTO tasks (slug, title, spec, level, parent_slug, state, priority, "
        "created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (slug, title, spec, level, parent_slug, state, priority, now, now),
    )
    return get(conn, slug)  # type: ignore[return-value]


def open_count(conn: sqlite3.Connection) -> int:
    """Tasks that are claimable or claimed right now — the working set size."""
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM tasks WHERE deleted_at IS NULL "
        "AND state IN ('pending', 'active')"
    ).fetchone()
    return int(row["n"])


def promote(conn: sqlite3.Connection, cap: int = WIP_CAP) -> List[str]:
    """Move the best of the backlog into the working set when a slot frees.

    Called when a cycle opens, so every hour starts by filling its own working set
    from the backlog in priority order. Without this the backlog is a second queue
    nobody drains, which is just a tidier way of losing work.
    """
    promoted: List[str] = []
    now = db.utcnow()
    with db.transaction(conn):
        room = cap - open_count(conn)
        if room <= 0:
            return promoted
        rows = conn.execute(
            "SELECT id, slug FROM tasks WHERE state = 'backlog' AND deleted_at IS NULL "
            "ORDER BY priority DESC, id ASC LIMIT ?", (room,),
        ).fetchall()
        for row in rows:
            conn.execute(
                "UPDATE tasks SET state = 'pending', updated_at = ? WHERE id = ?",
                (now, row["id"]),
            )
            promoted.append(row["slug"])
    return promoted


def get(conn: sqlite3.Connection, slug: str) -> Optional[Dict[str, Any]]:
    row = conn.execute("SELECT * FROM tasks WHERE slug = ?", (slug,)).fetchone()
    return dict(row) if row else None


def list_tasks(conn: sqlite3.Connection, state: Optional[str] = None,
               limit: int = 100) -> List[Dict[str, Any]]:
    if state:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE state = ? AND deleted_at IS NULL "
            "ORDER BY priority DESC, id LIMIT ?", (state, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE deleted_at IS NULL ORDER BY priority DESC, id LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def next_pending(conn: sqlite3.Connection) -> Optional[Dict[str, Any]]:
    """What `claim()` would hand out, without taking it. Safe to call any time."""
    row = conn.execute(
        "SELECT * FROM tasks WHERE state = 'pending' AND deleted_at IS NULL "
        "ORDER BY priority DESC, id ASC LIMIT 1"
    ).fetchone()
    return dict(row) if row else None


def claim(conn: sqlite3.Connection, agent: str,
          lease_seconds: int = DEFAULT_LEASE_SECONDS) -> Optional[Dict[str, Any]]:
    """Take the next task, or return None when the queue is empty.

    The whole body is one `BEGIN IMMEDIATE` transaction: expiring stale leases and
    taking the task happen together, so two agents racing for the last task cannot
    both win.
    """
    now = db.utcnow()
    deadline = db.utc_in(lease_seconds)
    with db.transaction(conn):
        conn.execute(
            "UPDATE tasks SET state = 'pending', owner = NULL, lease_until = NULL, "
            "updated_at = ? WHERE state = 'active' AND lease_until IS NOT NULL "
            "AND lease_until < ? AND deleted_at IS NULL",
            (now, now),
        )
        row = conn.execute(
            "SELECT id, slug FROM tasks WHERE state = 'pending' AND deleted_at IS NULL "
            "ORDER BY priority DESC, id ASC LIMIT 1"
        ).fetchone()
        if row is None:
            return None
        conn.execute(
            "UPDATE tasks SET state = 'active', owner = ?, lease_until = ?, "
            "attempts = attempts + 1, updated_at = ? WHERE id = ?",
            (agent, deadline, now, row["id"]),
        )
    return get(conn, row["slug"])


def complete(conn: sqlite3.Connection, slug: str, summary: str = "",
             status: str = "done") -> Dict[str, Any]:
    """Finish a task: `done` or `failed`, with the reason kept in `result`."""
    if status not in ("done", "failed", "blocked"):
        raise ValueError(f"cannot complete a task as {status!r}")
    task = get(conn, slug)
    if task is None:
        raise KeyError(f"no task {slug!r}")
    now = db.utcnow()
    with db.transaction(conn):
        conn.execute(
            "UPDATE tasks SET state = ?, owner = NULL, lease_until = NULL, "
            "result = ?, updated_at = ? WHERE slug = ?",
            (status, summary, now, slug),
        )
    db.add_event(conn, kind="progress" if status == "done" else "error",
                 subject=slug, body={"status": status, "summary": summary})
    return get(conn, slug)  # type: ignore[return-value]


def edit(conn: sqlite3.Connection, slug: str, *, spec: Optional[str] = None,
         title: Optional[str] = None,
         priority: Optional[int] = None) -> Dict[str, Any]:
    """Rewrite a task's spec, title or priority, and nothing else.

    The queue could add, claim, complete, release and block a task but never
    change one, so a spec that a measurement falsified could only be worked
    around or failed. A spec is a hypothesis: when an hour proves it wrong, the
    record should carry the corrected one rather than a note beside it.

    Deliberately narrow. `state`, `attempts`, `owner` and `lease_until` are not
    editable here — those belong to claim, release, block and complete, and an
    edit that could also set them would be a way to move work without a lease.
    A `done` task is refused outright: its spec is the record of what was
    actually built, and rewriting it rewrites history.
    """
    task = get(conn, slug)
    if task is None:
        raise KeyError(f"no task {slug!r}")
    if task["state"] == "done":
        raise ValueError(f"task {slug!r} is done; its spec is the record of what was built")
    sets: List[str] = []
    params: List[Any] = []
    if title is not None:
        if not title.strip():
            raise ValueError("a title cannot be emptied")
        sets.append("title = ?")
        params.append(title)
    if spec is not None:
        if not spec.strip():
            raise ValueError("a spec cannot be emptied; fail the task instead")
        sets.append("spec = ?")
        params.append(spec)
    if priority is not None:
        if not 0 <= priority <= 100:
            raise ValueError(f"priority {priority} is outside 0..100")
        sets.append("priority = ?")
        params.append(priority)
    if not sets:
        raise ValueError("nothing to edit: give --spec, --title or --priority")
    sets.append("updated_at = ?")
    params.extend([db.utcnow(), slug])
    with db.transaction(conn):
        conn.execute(f"UPDATE tasks SET {', '.join(sets)} WHERE slug = ?", params)
    return get(conn, slug)  # type: ignore[return-value]


def release(conn: sqlite3.Connection, slug: str, reason: str = "") -> Dict[str, Any]:
    """Give a claimed task back without calling it done or failed.

    Used when the hour ran out mid-task: the work is not wrong, it is unfinished,
    and the next hour should start it again.
    """
    task = get(conn, slug)
    if task is None:
        raise KeyError(f"no task {slug!r}")
    with db.transaction(conn):
        conn.execute(
            "UPDATE tasks SET state = 'pending', owner = NULL, lease_until = NULL, "
            "result = ?, updated_at = ? WHERE slug = ?",
            (reason, db.utcnow(), slug),
        )
    return get(conn, slug)  # type: ignore[return-value]


def block(conn: sqlite3.Connection, slug: str, why: str,
          cycle_no: Optional[int] = None) -> Dict[str, Any]:
    """Park a task on something outside the loop's control, and record what.

    A blocked task is not a graveyard entry: the handoff prints every blocked task
    with its reason, and the builder must either escalate it or fail it in the next
    hour. What it must not do is leave it blocked for a week.
    """
    task = get(conn, slug)
    if task is None:
        raise KeyError(f"no task {slug!r}")
    if not why.strip():
        raise ValueError("a block needs a reason; 'blocked' on its own teaches nothing")
    with db.transaction(conn):
        conn.execute(
            "UPDATE tasks SET state = 'blocked', owner = NULL, lease_until = NULL, "
            "result = ?, updated_at = ? WHERE slug = ?",
            (why, db.utcnow(), slug),
        )
    db.add_event(conn, kind="error", subject=slug, body={"blocked": why}, cycle_no=cycle_no)
    return get(conn, slug)  # type: ignore[return-value]


def stats(conn: sqlite3.Connection) -> Dict[str, int]:
    rows = conn.execute(
        "SELECT state, COUNT(*) AS n FROM tasks WHERE deleted_at IS NULL GROUP BY state"
    ).fetchall()
    counts = {state: 0 for state in STATES}
    for row in rows:
        counts[row["state"]] = int(row["n"])
    counts["total"] = sum(counts[state] for state in STATES)
    return counts


# -- approaches: what was already tried, and why it died --------------------

VERDICTS = ("trying", "worked", "failed", "abandoned")


def record_approach(conn: sqlite3.Connection, slug: str, approach: str,
                    verdict: str = "trying", why: str = "",
                    cycle_no: Optional[int] = None) -> Dict[str, Any]:
    """Remember one way of doing this task, and what came of it.

    This is the table that stops an hour repeating a dead end. "The task failed"
    is not actionable; "we tried tokenizers, it is not installable on this box"
    is. The next hour reads these before it chooses an approach.
    """
    if verdict not in VERDICTS:
        raise ValueError(f"verdict {verdict!r} is not one of {', '.join(VERDICTS)}")
    if not approach.strip():
        raise ValueError("an approach needs a description; an empty one records nothing")
    cursor = conn.execute(
        "INSERT INTO approaches (task_slug, approach, verdict, why, cycle_no, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (slug, approach.strip(), verdict, why, cycle_no, db.utcnow()),
    )
    return {"id": int(cursor.lastrowid), "task_slug": slug, "approach": approach.strip(),
            "verdict": verdict, "why": why}


def approaches(conn: sqlite3.Connection, slug: Optional[str] = None,
               limit: int = 50) -> List[Dict[str, Any]]:
    if slug:
        rows = conn.execute(
            "SELECT * FROM approaches WHERE task_slug = ? AND deleted_at IS NULL "
            "ORDER BY id DESC LIMIT ?", (slug, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM approaches WHERE deleted_at IS NULL ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def dead_ends(conn: sqlite3.Connection, slug: str) -> List[str]:
    """The approaches already ruled out for this task — what NOT to try again."""
    rows = conn.execute(
        "SELECT approach, why FROM approaches WHERE task_slug = ? "
        "AND verdict IN ('failed', 'abandoned') AND deleted_at IS NULL ORDER BY id",
        (slug,),
    ).fetchall()
    return [f"{row['approach']} — {row['why']}" if row["why"] else row["approach"]
            for row in rows]


def escalate(conn: sqlite3.Connection, slug: str, why: str, next_approach: str,
             cycle_no: Optional[int] = None) -> Dict[str, Any]:
    """Give up on this approach, keep the task, and say what to try instead.

    The difference between this and `fail` is the whole point: `fail` says the task
    cannot be done as specified, `escalate` says *this way* of doing it cannot.
    The task goes back to `pending` so the next hour picks it up with a different
    approach, and the dead end is on the record so nobody tries it twice.
    """
    task = get(conn, slug)
    if task is None:
        raise KeyError(f"no task {slug!r}")
    if not why.strip():
        raise ValueError("an escalation needs a reason; 'it did not work' teaches nothing")
    if not next_approach.strip():
        raise ValueError("an escalation needs the next approach to try")

    record_approach(conn, slug, why.split(".")[0][:120] or why, "failed", why, cycle_no)
    record_approach(conn, slug, next_approach, "trying", "chosen after the previous attempt failed",
                    cycle_no)
    with db.transaction(conn):
        conn.execute(
            "UPDATE tasks SET state = 'pending', owner = NULL, lease_until = NULL, "
            "result = ?, updated_at = ? WHERE slug = ?",
            (f"escalated: {why}", db.utcnow(), slug),
        )
    db.add_event(conn, kind="decision", subject=slug,
                 body={"escalated": why, "next": next_approach}, cycle_no=cycle_no)
    return {"task": get(conn, slug), "next_approach": next_approach,
            "dead_ends": dead_ends(conn, slug)}
