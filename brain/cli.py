"""`python -m brain` — the commands an hourly agent runs.

Every command is one verb and prints something a person or an agent can act on.
There is no command that deletes, on purpose.

    python -m brain init                      create the store
    python -m brain import --dir brain/state   rebuild the store from a snapshot
    python -m brain status                    where we are
    python -m brain cycle begin --agent hour-05
    python -m brain cycle end --cycle-no 5 --summary "…"
    python -m brain handoff                   what the next hour needs, as markdown
    python -m brain next                      what would be claimed
    python -m brain claim --agent hour-05     claim it
    python -m brain done --slug x --summary "…"
    python -m brain fail --slug x --error "…"
    python -m brain release --slug x --reason "…"
    python -m brain task add --slug x --title "…" [--priority 80]
    python -m brain task edit --slug x --spec "…"     # a spec is a hypothesis
    python -m brain task list [--state pending]
    python -m brain goal set --text "…"        record the goal in meta
    python -m brain goal show                  read it back
    python -m brain note add --title "…" --body "…"
    python -m brain metric add --name answer --value 0.149 --n 1259 \
                               --ci-low 0.13 --ci-high 0.17
    python -m brain blob put --file doc.txt --kind document
    python -m brain addr put --addr doc:12 --file doc.txt --label "pricing page"
    python -m brain addr get --addr doc:12
    python -m brain event add --kind finding --subject x --body '{"a":1}'
    python -m brain export --dir brain/state
    python -m brain serve --port 8788
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import api, cycle, db, export, guard, queue


def _print(value) -> None:
    if isinstance(value, str):
        print(value)
    else:
        print(json.dumps(value, indent=2, ensure_ascii=False, default=str))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="brain", description=__doc__.split("\n")[0])
    parser.add_argument("--db", default=None, help="path to brain.db")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="create the store")

    p_goal = sub.add_parser("goal", help="the goal, kept in meta")
    goal_sub = p_goal.add_subparsers(dest="action", required=True)
    g_set = goal_sub.add_parser("set")
    g_set.add_argument("--text", required=True)
    goal_sub.add_parser("show")

    p_import = sub.add_parser("import", help="rebuild the store from a snapshot")
    p_import.add_argument("--dir", required=True, action="append",
                          help="snapshot folder; repeat to import oldest first")
    p_import.add_argument("--check", dest="check", action=argparse.BooleanOptionalAction,
                          default=True,
                          help="verify each snapshot against its manifest and refuse a "
                               "short import (default: on; --no-check skips it)")

    p_guard = sub.add_parser("guard", help="is this hour already claimed? (read-only)")
    p_guard.add_argument("--ref", default="origin/ai-dev")
    p_guard.add_argument("--repo", default=".")
    p_guard.add_argument("--local-dir", dest="local_dir", default=guard.STATE_DIR)
    p_guard.add_argument("--strict", action="store_true",
                         help="exit 3 when the hour is already claimed")

    p_cycle = sub.add_parser("cycle", help="open and close an hour")
    cycle_sub = p_cycle.add_subparsers(dest="action", required=True)
    c_begin = cycle_sub.add_parser("begin")
    c_begin.add_argument("--agent", required=True)
    c_begin.add_argument("--cycle-no", dest="cycle_no", type=int, default=None,
                         help="pin the number; a number already in the store is refused")
    c_end = cycle_sub.add_parser("end")
    c_end.add_argument("--cycle-no", dest="cycle_no", type=int, required=True)
    c_end.add_argument("--status", default="done",
                       choices=["done", "failed", "abandoned"])
    c_end.add_argument("--summary", default="")
    cycle_sub.add_parser("show")

    p_status = sub.add_parser("status", help="counts, goal, last cycle")
    p_status.add_argument("--json", action="store_true")

    p_handoff = sub.add_parser("handoff", help="what the next hour needs")
    p_handoff.add_argument("--json", action="store_true")
    p_handoff.add_argument("--cycles", type=int, default=cycle.DEFAULT_CYCLES)

    sub.add_parser("next", help="what claim would hand out")

    p_claim = sub.add_parser("claim", help="claim the next task")
    p_claim.add_argument("--agent", required=True)
    p_claim.add_argument("--lease", type=int, default=queue.DEFAULT_LEASE_SECONDS)

    for name, help_text in (("done", "mark a task done"), ("fail", "mark a task failed")):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--slug", required=True)
        p.add_argument("--summary" if name == "done" else "--error", dest="text", default="")

    p_release = sub.add_parser("release", help="hand a task back, unfinished")
    p_release.add_argument("--slug", required=True)
    p_release.add_argument("--reason", default="")

    p_task = sub.add_parser("task", help="tasks")
    task_sub = p_task.add_subparsers(dest="action", required=True)
    t_add = task_sub.add_parser("add")
    t_add.add_argument("--slug", required=True)
    t_add.add_argument("--title", required=True)
    t_add.add_argument("--spec", default="")
    t_add.add_argument("--level", default="L3")
    t_add.add_argument("--priority", type=int, default=50)
    t_list = task_sub.add_parser("list")
    t_list.add_argument("--state", default=None)
    t_esc = task_sub.add_parser("escalate", help="this approach failed; try another")
    t_esc.add_argument("--slug", required=True)
    t_esc.add_argument("--why", required=True)
    t_esc.add_argument("--next", dest="next_approach", required=True)
    t_block = task_sub.add_parser("block", help="park on something outside the loop")
    t_block.add_argument("--slug", required=True)
    t_block.add_argument("--why", required=True)
    t_edit = task_sub.add_parser("edit", help="rewrite a spec, title or priority")
    t_edit.add_argument("--slug", required=True)
    t_edit.add_argument("--spec", default=None)
    t_edit.add_argument("--title", default=None)
    t_edit.add_argument("--priority", type=int, default=None)

    p_approach = sub.add_parser("approach", help="what was already tried")
    approach_sub = p_approach.add_subparsers(dest="action", required=True)
    a_add = approach_sub.add_parser("add")
    a_add.add_argument("--slug", required=True)
    a_add.add_argument("--approach", required=True)
    a_add.add_argument("--verdict", default="trying", choices=list(queue.VERDICTS))
    a_add.add_argument("--why", default="")
    a_list = approach_sub.add_parser("list")
    a_list.add_argument("--slug", default=None)

    p_note = sub.add_parser("note", help="notes")
    note_sub = p_note.add_subparsers(dest="action", required=True)
    n_add = note_sub.add_parser("add")
    n_add.add_argument("--title", required=True)
    n_add.add_argument("--body", required=True)
    n_add.add_argument("--slug", default=None)
    note_sub.add_parser("list")

    p_metric = sub.add_parser("metric", help="measurements")
    metric_sub = p_metric.add_subparsers(dest="action", required=True)
    m_add = metric_sub.add_parser("add")
    m_add.add_argument("--name", required=True)
    m_add.add_argument("--value", type=float, required=True)
    m_add.add_argument("--unit", default="")
    m_add.add_argument("--n", type=int, default=None)
    m_add.add_argument("--ci-low", dest="ci_low", type=float, default=None)
    m_add.add_argument("--ci-high", dest="ci_high", type=float, default=None)
    m_add.add_argument("--note", default="")
    metric_sub.add_parser("list")

    p_blob = sub.add_parser("blob", help="content-addressed storage")
    blob_sub = p_blob.add_subparsers(dest="action", required=True)
    b_put = blob_sub.add_parser("put")
    b_put.add_argument("--file", required=True)
    b_put.add_argument("--kind", default="blob")

    p_addr = sub.add_parser("addr", help="the address registry")
    addr_sub = p_addr.add_subparsers(dest="action", required=True)
    a_put = addr_sub.add_parser("put")
    a_put.add_argument("--addr", required=True)
    a_put.add_argument("--file", required=True)
    a_put.add_argument("--kind", default="blob")
    a_put.add_argument("--label", default="")
    a_get = addr_sub.add_parser("get")
    a_get.add_argument("--addr", required=True)

    p_event = sub.add_parser("event", help="the journal")
    event_sub = p_event.add_subparsers(dest="action", required=True)
    e_add = event_sub.add_parser("add")
    e_add.add_argument("--kind", required=True)
    e_add.add_argument("--subject", default="")
    e_add.add_argument("--body", default="{}")
    event_sub.add_parser("list")

    p_export = sub.add_parser("export", help="write the JSON snapshot")
    p_export.add_argument("--dir", required=True)

    p_mirror = sub.add_parser("mirror", help="record that Drive was updated, and check it")
    mirror_sub = p_mirror.add_subparsers(dest="action", required=True)
    m_mark = mirror_sub.add_parser("mark", help="this cycle's Drive mirror succeeded")
    m_mark.add_argument("--cycle", type=int, required=True)
    mirror_sub.add_parser("check", help="exit 1 when the mirror is behind the store")
    p_export.add_argument("--allow-drop", dest="allow_drop", action="store_true",
                          help="write even when a table in the target directory would shrink")

    p_serve = sub.add_parser("serve", help="run the JSON server")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8788)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "serve":
        api.serve(args.db or db.DEFAULT_PATH, args.host, args.port)
        return 0

    # The guard answers a question about the branch and nothing else. It runs
    # before `db.init` on purpose: opening the store creates the file and writes
    # `meta`, and a refused hour must leave no trace at all.
    if args.command == "guard":
        report = guard.check(ref=args.ref, repo=args.repo, local_dir=args.local_dir)
        _print(report)
        print(guard.describe(report), file=sys.stderr)
        if report["status"] == "refused" and args.strict:
            return 3
        return 0

    conn = db.init(args.db)
    try:
        if args.command == "init":
            _print({"created": args.db or db.DEFAULT_PATH, **db.summary(conn)})
        elif args.command == "status":
            _print(db.summary(conn) if args.json else _status_text(conn))
        elif args.command == "import":
            # The manifest is the snapshot's own claim about itself. Reading it first
            # turns a truncated file from a quiet short store into a refusal, which is
            # the difference between an hour that knows it is missing work and one
            # that proceeds without it.
            if args.check:
                unchecked: List[str] = []
                for src in args.dir:
                    verdict = export.verify_snapshot(src)
                    if not verdict["checked"]:
                        unchecked.append(verdict["reason"])
                    elif not verdict["ok"]:
                        message = export.describe_disagreement(src, verdict["problems"])
                        _print({"error": message, "snapshot": src,
                                "problems": verdict["problems"]})
                        print(message, file=sys.stderr)
                        return 5
                for reason in unchecked:
                    print(f"warning: {reason}; nothing was verified", file=sys.stderr)
            # Oldest first: a later snapshot wins the natural-key check, so the
            # newest state is the one left in place.
            added = export.restore(conn, *args.dir)
            if args.check:
                short = export.imported_short(conn, *args.dir)
                if short:
                    tables = ", ".join(
                        f"{table} imported {counts['store']} of {counts['manifest']}"
                        for table, counts in short.items())
                    _print({"imported": added, "short": short,
                            "error": f"the import came up short: {tables}"})
                    print(f"import came up short: {tables}", file=sys.stderr)
                    return 6
            _print(added)
        elif args.command == "cycle" and args.action == "begin":
            try:
                _print(cycle.begin(conn, args.agent, args.cycle_no))
            except cycle.CycleExists as exc:
                _print({"error": str(exc)})
                return 4
        elif args.command == "cycle" and args.action == "end":
            _print(cycle.end(conn, args.cycle_no, args.status, args.summary))
        elif args.command == "cycle":
            _print(cycle.current(conn) or {"cycle": None, "note": "no cycle yet"})
        elif args.command == "handoff":
            bundle = cycle.handoff(conn, cycles=args.cycles)
            _print(bundle if args.json else cycle.render_handoff(bundle))
        elif args.command == "goal" and args.action == "set":
            goal = args.text.strip()
            if not goal:
                _print({"error": "the goal is empty; an empty goal is the same as no goal"})
                return 2
            db.set_meta(conn, "goal", goal)
            _print({"goal": db.get_meta(conn, "goal")})
        elif args.command == "goal":
            _print({"goal": db.get_meta(conn, "goal")})
        elif args.command == "next":
            _print(queue.next_pending(conn) or {"task": None, "note": "queue is empty"})
        elif args.command == "claim":
            task = queue.claim(conn, args.agent, args.lease)
            _print(task or {"task": None, "note": "nothing to claim"})
        elif args.command == "done":
            _print(queue.complete(conn, args.slug, args.text, "done"))
        elif args.command == "fail":
            _print(queue.complete(conn, args.slug, args.text, "failed"))
        elif args.command == "release":
            _print(queue.release(conn, args.slug, args.reason))
        elif args.command == "task" and args.action == "add":
            _print(queue.add_task(conn, args.slug, args.title, args.spec,
                                  args.level, None, args.priority))
        elif args.command == "task" and args.action == "escalate":
            _print(queue.escalate(conn, args.slug, args.why, args.next_approach))
        elif args.command == "task" and args.action == "block":
            _print(queue.block(conn, args.slug, args.why))
        elif args.command == "task" and args.action == "edit":
            _print(queue.edit(conn, args.slug, spec=args.spec, title=args.title,
                              priority=args.priority))
        elif args.command == "task":
            _print(queue.list_tasks(conn, args.state))
        elif args.command == "approach" and args.action == "add":
            _print(queue.record_approach(conn, args.slug, args.approach, args.verdict, args.why))
        elif args.command == "approach":
            _print(queue.approaches(conn, args.slug))
        elif args.command == "note" and args.action == "add":
            slug = args.slug or args.title.lower().replace(" ", "-")[:60]
            _print({"id": db.add_note(conn, slug, args.title, args.body)})
        elif args.command == "note":
            _print([dict(row) for row in db.notes(conn, limit=20)])
        elif args.command == "metric" and args.action == "add":
            _print({"id": db.add_metric(conn, args.name, args.value, args.unit, args.n,
                                        args.ci_low, args.ci_high, args.note)})
        elif args.command == "metric":
            _print([dict(row) for row in db.metrics(conn, limit=50)])
        elif args.command == "blob":
            with open(args.file, "rb") as handle:
                sha = db.put_blob(conn, handle.read(), args.kind)
            _print({"sha256": sha, "addresses": [row["addr"] for row in db.addresses_for(conn, sha)]})
        elif args.command == "addr" and args.action == "put":
            with open(args.file, "rb") as handle:
                sha = db.put_blob(conn, handle.read(), args.kind)
            db.put_address(conn, args.addr, sha, args.kind, args.label)
            _print({"addr": args.addr, "sha256": sha})
        elif args.command == "addr":
            row = db.get_address(conn, args.addr)
            _print(dict(row) if row else {"error": f"no address {args.addr}"})
        elif args.command == "event" and args.action == "add":
            try:
                body = json.loads(args.body)
            except json.JSONDecodeError as exc:
                _print({"error": f"--body is not JSON: {exc}"})
                return 2
            _print({"id": db.add_event(conn, args.kind, args.subject, body)})
        elif args.command == "event":
            _print([dict(row) for row in db.events(conn, limit=50)])
        elif args.command == "mirror" and args.action == "mark":
            db.set_meta(conn, "mirrored_cycle", str(args.cycle))
            db.set_meta(conn, "mirrored_at", db.utcnow())
            _print({"mirrored_cycle": args.cycle,
                    "mirrored_at": db.get_meta(conn, "mirrored_at")})
        elif args.command == "mirror":
            mirrored = int(db.get_meta(conn, "mirrored_cycle", "0") or 0)
            latest = int(db.summary(conn)["cycle_no"] or 0)
            behind = latest - mirrored
            _print({"mirrored_cycle": mirrored, "latest_cycle": latest,
                    "behind": behind, "mirrored_at": db.get_meta(conn, "mirrored_at", "never")})
            if behind > 0:
                print(f"MIRROR IS STALE: {behind} cycle(s) finished but were not mirrored")
                return 1
        elif args.command == "export":
            # Count before writing. A snapshot that loses rows imports cleanly and
            # hands the next hour a store that is quietly short, so the delta is
            # printed whether or not the write is allowed.
            drops = export.shrinking_tables(conn, args.dir)
            if drops:
                print(export.describe_drops(drops), file=sys.stderr)
                if not args.allow_drop:
                    _print({"error": "export would shrink a table; "
                                     "pass --allow-drop if the loss is intended",
                            "drops": drops})
                    return 5
            written = export.snapshot(conn, args.dir, allow_drop=args.allow_drop)
            import os
            written["HANDOFF.md"] = export.write_handoff(
                conn, os.path.join(args.dir, "HANDOFF.md"))
            _print(written)
        else:
            print(f"nothing to do for {args.command}", file=sys.stderr)
            return 2
    finally:
        conn.close()
    return 0


def _status_text(conn) -> str:
    state = db.summary(conn)
    counts = queue.stats(conn)
    lines = [
        f"cycle      {state['cycle_no']}",
        f"goal       {state['goal'] or '(not set)'}",
        f"tasks      {counts['pending']} pending · {counts['active']} active · "
        f"{counts['done']} done · {counts['failed']} failed · {counts['blocked']} blocked",
        f"notes      {state['notes']}",
        f"blobs      {state['blobs']} ({state['addresses']} addresses)",
        f"events     {state['events']}",
        f"db         {db.DEFAULT_PATH}",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
