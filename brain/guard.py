"""Is this hour already claimed? — the check that runs before the hour starts.

Cycle 2 was closed twice. Two sandboxes started within two minutes of each other,
each restored its own `brain.db`, and `queue.claim()` is atomic *per store* — not
per branch — so both claimed `m0-first-cycle` and both wrote a cycle 2. The store
could not see the other clone, and nothing looked at the branch before starting.

This module looks at the branch. It is read-only by construction:

- it opens no database (the CLI dispatches it before `db.init`, so a refused hour
  does not even create `brain.db`);
- it writes no file and no cycle, so a refused hour leaves no trace beyond the
  log line the scheduler keeps;
- it answers one question with a `status` of `go` or `refused`, and a refusal
  exits **0** so the scheduler does not retry it. `--strict` turns a refusal into
  exit 3 for a shell that wants to branch on it.

The three refusals, in the order they are checked:

1. **The newest cycle on the branch started inside this hour.** Somebody is
   already running it. Wait for the next hour.
2. **The branch's snapshot is newer than this clone's.** This clone pulled before
   the other one pushed, so it would work from state that is already behind.
   `git pull --rebase` first, then the check passes.
3. **The branch's code is newer than its state.** An hour committed code that
   touches `brain/` or `vrusha/` and never ran `brain export`, so the store it
   hands the next hour is behind the code on the same branch — the 09:00 hour
   did exactly that with `2e49bc1` and `1f3fc73`. It is the same divergence as
   refusal 2 read backwards, and equally wrong to build on. Export (and commit
   the state) before running, or adopt the ref's snapshot. The export commit
   itself touches `brain/state/`, so that path is excluded from the comparison:
   otherwise every correctly exported hour would look stale.
"""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

#: Where the committed snapshot lives, relative to the repository root.
STATE_DIR = os.path.join("brain", "state")
SNAPSHOT = os.path.join(STATE_DIR, "snapshot.json")
CYCLES = os.path.join(STATE_DIR, "cycles.json")

#: The paths whose commits are code, and the one path inside them that is state.
#: A commit touching only `brain/state/` *is* the export, so counting it would
#: make every correctly exported hour look stale by its own export commit.
CODE_PATHS = ("brain", "vrusha")
STATE_PATHSPEC = ":(exclude)brain/state"


def parse_ts(text: Optional[str]) -> Optional[datetime]:
    """Read the one timestamp format this store writes, and be lenient anyway.

    The store writes `2026-12-23T05:37:49Z`. A hand-edited or imported row may
    carry `+00:00`, or a fractional second. Anything unparseable is `None`: a
    guard that raises on a malformed timestamp is a guard that stops the hour for
    the wrong reason.
    """
    if not text:
        return None
    raw = str(text).strip().replace("Z", "+00:00")
    try:
        stamp = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def hour_window(now: Optional[datetime] = None) -> Tuple[datetime, datetime]:
    """The UTC hour `now` falls in, as `[start, end)`."""
    moment = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    start = moment.replace(minute=0, second=0, microsecond=0)
    return start, start.replace(minute=59, second=59, microsecond=999999)


def _iso(stamp: Optional[datetime]) -> Optional[str]:
    if stamp is None:
        return None
    return stamp.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _git_show(repo: str, ref: str, path: str) -> Optional[str]:
    """`git show <ref>:<path>` — a read of the branch, never a checkout.

    Returns `None` for every failure, because "the ref is not here" and "the file
    is not there" both mean the same thing to the caller: nothing on the branch
    has claimed this hour.
    """
    try:
        proc = subprocess.run(
            ["git", "-C", repo, "show", f"{ref}:{path}"],
            capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


def _newest_code_commit(repo: str, ref: str) -> Tuple[Optional[str], Optional[datetime]]:
    """The newest commit on `ref` that changed code, as `(sha, committed_at)`.

    Code means `brain/` or `vrusha/` minus `brain/state/`, because the export
    writes its snapshot into `brain/state/` and a commit that only moves the
    state is the export itself, not a change the state has yet to catch up with.
    A `git log` that fails, or a ref with no such commit, answers `(None, None)`:
    absent evidence is not evidence of staleness.
    """
    try:
        proc = subprocess.run(
            ["git", "-C", repo, "log", "-1", "--format=%H %cI", ref, "--",
             *CODE_PATHS, STATE_PATHSPEC],
            capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None, None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None, None
    parts = proc.stdout.strip().split(None, 1)
    if len(parts) != 2:
        return None, None
    return parts[0], parse_ts(parts[1])


def _loads(text: Optional[str]) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None


def _newest_cycle(payload: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The highest `cycle_no` that has not been soft-deleted."""
    if not payload:
        return None
    rows = [row for row in payload.get("cycles", [])
            if isinstance(row, dict) and row.get("deleted_at") is None]
    if not rows:
        return None
    return max(rows, key=lambda row: int(row.get("cycle_no") or 0))


def _local_generated_at(local_dir: str) -> Optional[datetime]:
    path = os.path.join(local_dir, "snapshot.json")
    try:
        with open(path, encoding="utf-8") as handle:
            manifest = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return None
    return parse_ts(manifest.get("generated_at")) if isinstance(manifest, dict) else None


def check(ref: str = "origin/ai-dev", now: Optional[datetime] = None,
          repo: str = ".", local_dir: str = STATE_DIR) -> Dict[str, Any]:
    """Answer `go` or `refused` for this hour, from the branch, without writing.

    `repo` is the working tree to run `git -C` in, `ref` the branch to read, and
    `local_dir` the snapshot directory to compare against. `now` exists so the
    tests can place the clock; a real hour passes nothing.
    """
    moment = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    start, end = hour_window(moment)

    remote_manifest = _loads(_git_show(repo, ref, SNAPSHOT))
    remote_cycles = _newest_cycle(_loads(_git_show(repo, ref, CYCLES)))
    remote_generated = parse_ts((remote_manifest or {}).get("generated_at"))
    local_generated = _local_generated_at(local_dir)
    code_sha, code_committed = _newest_code_commit(repo, ref)

    report: Dict[str, Any] = {
        "status": "go",
        "reason": "",
        "cycle_no": None,
        "ref": ref,
        "hour": f"{_iso(start)}..{_iso(end)}",
        "checked_at": _iso(moment),
        "remote_generated_at": _iso(remote_generated),
        "local_generated_at": _iso(local_generated),
        "remote_code_at": _iso(code_committed),
        "remote_code_sha": code_sha,
        "warnings": [],
    }

    if remote_manifest is None and remote_cycles is None:
        report["reason"] = f"no committed state on {ref}; nothing has claimed this hour"
        return report

    started = parse_ts((remote_cycles or {}).get("started_at"))
    if remote_cycles is not None and started is not None and start <= started <= end:
        report["status"] = "refused"
        report["cycle_no"] = int(remote_cycles.get("cycle_no") or 0)
        report["reason"] = f"this hour is already claimed by cycle {report['cycle_no']}"
        return report

    if remote_generated is not None and local_generated is not None \
            and remote_generated > local_generated:
        report["status"] = "refused"
        report["cycle_no"] = int((remote_cycles or {}).get("cycle_no") or 0) or None
        report["reason"] = (
            f"the state on {ref} is newer than this clone "
            f"(remote {_iso(remote_generated)}, local {_iso(local_generated)}); "
            f"pull --rebase before running"
        )
        return report

    if code_committed is not None and remote_generated is not None \
            and code_committed > remote_generated:
        report["status"] = "refused"
        report["cycle_no"] = int((remote_cycles or {}).get("cycle_no") or 0) or None
        report["reason"] = (
            f"the code on {ref} is newer than its state "
            f"({(code_sha or '')[:7]} committed {_iso(code_committed)}, snapshot "
            f"generated_at {_iso(remote_generated)}); an hour committed code and "
            f"never exported — export the store and commit it, or adopt the ref's "
            f"snapshot, before running"
        )
        return report

    if remote_cycles is not None and remote_cycles.get("status") == "running" \
            and started is not None and started < start:
        report["warnings"].append(
            f"cycle {remote_cycles.get('cycle_no')} has been running since "
            f"{_iso(started)} and was never closed"
        )

    if remote_cycles is not None:
        report["cycle_no"] = int(remote_cycles.get("cycle_no") or 0) or None
        report["reason"] = (
            f"cycle {report['cycle_no']} started at {_iso(started)} is not in this hour"
        )
    else:
        report["reason"] = "the branch carries no cycle yet"
    return report


def describe(report: Dict[str, Any]) -> str:
    """The one line a log wants: the verdict, and why."""
    head = "go" if report["status"] == "go" else "refused"
    return f"{head}: {report['reason']}"


def main(argv: Optional[List[str]] = None) -> int:
    """`python -m brain.guard` — the check, standalone, for a shell that wants it."""
    import argparse

    parser = argparse.ArgumentParser(prog="brain.guard", description=__doc__.split("\n")[0])
    parser.add_argument("--ref", default="origin/ai-dev")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--local-dir", default=STATE_DIR)
    parser.add_argument("--strict", action="store_true",
                        help="exit 3 when the hour is already claimed")
    args = parser.parse_args(argv)

    report = check(ref=args.ref, repo=args.repo, local_dir=args.local_dir)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(describe(report))
    if report["status"] == "refused" and args.strict:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
