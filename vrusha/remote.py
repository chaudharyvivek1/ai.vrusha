"""Remote agents: the same protocol over HTTP.

An L4 agent on another machine needs two things from the board — append and read —
and nothing else. This is the client for those two calls, and the server side is
two routes in `serve.py`.

**What breaks when a second machine joins, stated plainly.** `seq` is allocated by
the *server*, in one transaction, so it stays dense and monotonic while there is one
server. Add a second and `seq` is no longer global: two servers hand out 1, 2, 3
independently and the log has no single order. That is why `docs/AGENTS.md` §3 says
the blackboard is per-run and the log is append-only — a real log replaces this
server without any agent changing.

Until then: **one server, one writer, one order.** The client refuses to pretend
otherwise by never allocating a `seq` itself.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Optional


class RemoteError(RuntimeError):
    """The server said no, or was not there."""


@dataclass
class RemoteBoard:
    """A blackboard on another machine, reached over HTTP."""

    url: str
    timeout: float = 10.0

    def _call(self, path: str, payload: Optional[dict] = None) -> dict:
        base = self.url.rstrip("/")
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["content-type"] = "application/json"
        request = urllib.request.Request(base + path, data=data, headers=headers,
                                         method="POST" if data else "GET")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:200]
            raise RemoteError(f"{path}: HTTP {exc.code} {detail}") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise RemoteError(f"{path}: {exc}") from exc

    def append(self, run: str, *, task: str = "", agent: str = "",
               kind: str = "finding", summary: str = "",
               refs: Optional[List[str]] = None,
               payload: Optional[dict] = None) -> dict:
        """Write one entry. The **server** allocates `seq`, never the client."""
        return self._call("/board", {"run": run, "task": task, "agent": agent,
                                     "kind": kind, "summary": summary,
                                     "refs": list(refs or []),
                                     "payload": payload or {}})

    def since(self, run: str, seq: int = 0, limit: int = 100) -> List[dict]:
        answer = self._call(f"/board?run={run}&since={int(seq)}&limit={int(limit)}")
        return list(answer.get("entries", []))

    def claim(self, run: str, task: str, agent: str, ttl: float = 60.0) -> dict:
        return self._call("/claim", {"run": run, "task": task, "agent": agent,
                                     "ttl": float(ttl)})

    def complete(self, run: str, task: str, agent: str,
                 status: str = "done") -> dict:
        return self._call("/complete", {"run": run, "task": task, "agent": agent,
                                        "status": status})

    def agents(self, run: str) -> dict:
        return self._call(f"/agents?run={run}")


# ---------------------------------------------------------------------------
# Adapters: the same loop, over the wire
# ---------------------------------------------------------------------------

#: The orchestrator talks to a board, a claim table and a registry. These three
#: classes let it talk to a **server** instead, so `run_remote` is `run_stages` with
#: a different transport rather than a second copy of the loop. The copies had
#: byte-identical `work()` bodies and cost three errors in three waves.


class RemoteBlackboard:
    """`Blackboard.append` and `.since`, over HTTP."""

    def __init__(self, board: "RemoteBoard"):
        self.board = board

    def append(self, run: str, *, task: str = "", agent: str = "",
               kind: str = "finding", summary: str = "",
               refs: Optional[List[str]] = None, payload: Optional[dict] = None):
        answer = self.board.append(run, task=task, agent=agent, kind=kind,
                                   summary=summary, refs=refs, payload=payload)
        return _RemoteEntry(seq=int(answer.get("seq", 0)), task=task, agent=agent,
                            kind=kind, summary=summary, refs=list(refs or []))

    def since(self, run: str, seq: int = 0, limit: int = 100):
        return [_RemoteEntry(seq=int(row.get("seq", 0)), task=row.get("task", ""),
                             agent=row.get("agent", ""), kind=row.get("kind", ""),
                             summary=row.get("summary", ""),
                             refs=list(row.get("refs") or []))
                for row in self.board.since(run, seq, limit=limit)]


@dataclass
class _RemoteEntry:
    """Just enough of an entry for the loop: it reads `seq`, `kind` and `summary`."""

    seq: int
    task: str = ""
    agent: str = ""
    kind: str = ""
    summary: str = ""
    refs: list = None


class RemoteClaims:
    """`Claims.claim` and `.complete`, over HTTP."""

    def __init__(self, board: "RemoteBoard"):
        self.board = board

    def claim(self, run: str, task: str, agent: str, ttl: float = 60.0):
        answer = self.board.claim(run, task, agent, ttl=ttl)
        return _RemoteGrant(granted=bool(answer.get("granted")),
                            reason=str(answer.get("reason", "")))

    def complete(self, run: str, task: str, agent: str, status: str = "done"):
        return bool(self.board.complete(run, task, agent, status=status).get("ok"))


@dataclass
class _RemoteGrant:
    granted: bool
    reason: str = ""


class RemoteRegistry:
    """The registry is **server-side state**; a remote worker does not own slots.

    `register` and `release` are no-ops rather than fake calls: a slot is a fact
    about this process, and pretending a remote process holds one locally would make
    `registry.summary()` lie.
    """

    def __init__(self, board: Optional["RemoteBoard"] = None):
        self.board = board

    def open_run(self, run: str) -> None:
        return None

    def register(self, run: str, name: str, *, level: str = "L3",
                 skill: str = "") -> "_RemoteSlot":
        return _RemoteSlot(registered=True)

    def release(self, run: str, name: str) -> bool:
        return True


@dataclass
class _RemoteSlot:
    registered: bool = True


def adapters(base_url: str):
    """`(blackboard, claims, registry)` that talk to a server at `base_url`."""
    board = RemoteBoard(base_url)
    return RemoteBlackboard(board), RemoteClaims(board), RemoteRegistry(board)
