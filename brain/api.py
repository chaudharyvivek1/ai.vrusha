"""The JSON server: the read path in front of the store.

The rule this implements is the one the project already follows — **JSON first,
SQLite behind it**. An agent asks the server what the state is, and only the
server touches the database. That keeps one writer discipline in one place, and it
means a sub-agent in another process does not need to know the schema.

It is `http.server` from the standard library on purpose: no dependency, no
framework, and it starts in milliseconds on a two-core machine. It binds to
127.0.0.1 unless told otherwise, because it has no authentication and the right
default for a store with no password is *not reachable*.

Routes
------
    GET  /                 route index
    GET  /health           is it up, and where is the file
    GET  /state            counts, goal, last cycle
    GET  /handoff?cycles=3 everything the next hour needs
    GET  /tasks?state=     the queue
    GET  /tasks/next       what `claim` would hand out (no mutation)
    GET  /notes?limit=
    GET  /metrics?name=
    GET  /events?since=
    POST /claim            {agent, lease_seconds} -> one task or null
    POST /complete         {slug, status, summary}
    POST /task             {slug, title, spec, priority}
    POST /note             {title, body, cycle_no}
    POST /metric           {name, value, unit, n, ci_low, ci_high}
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from . import cycle, db, queue

MAX_BODY = 1 << 20  # 1 MiB: a note or a task, never a document


def _rows(rows) -> list:
    return [dict(row) for row in rows]


class Handler(BaseHTTPRequestHandler):
    server_version = "vrusha-brain/0.1"
    db_path: str = ""

    # -- plumbing ---------------------------------------------------------

    def log_message(self, fmt: str, *args: Any) -> None:  # keep the console quiet
        if os.environ.get("BRAIN_VERBOSE"):
            super().log_message(fmt, *args)

    def _send(self, code: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _conn(self):
        return db.connect(self.db_path)

    def _body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        if length > MAX_BODY:
            raise ValueError(f"body of {length} bytes is over the {MAX_BODY} limit")
        raw = self.rfile.read(length)
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"body is not JSON: {exc}") from exc
        if not isinstance(parsed, dict):
            raise ValueError("body must be a JSON object")
        return parsed

    @staticmethod
    def _one(query: Dict[str, list], key: str, default: str = "") -> str:
        values = query.get(key)
        return values[0] if values else default

    # -- routes -----------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        parsed = urlparse(self.path)
        path, query = parsed.path.rstrip("/") or "/", parse_qs(parsed.query)
        conn = self._conn()
        try:
            if path == "/":
                return self._send(200, {"service": "vrusha-brain", "routes": {
                    "GET": ["/health", "/state", "/handoff", "/tasks", "/tasks/next",
                            "/notes", "/metrics", "/events"],
                    "POST": ["/claim", "/complete", "/task", "/note", "/metric"],
                }})
            if path == "/health":
                return self._send(200, {"ok": True, "db": self.db_path})
            if path == "/state":
                return self._send(200, db.summary(conn))
            if path == "/handoff":
                return self._send(200, cycle.handoff(
                    conn,
                    cycles=int(self._one(query, "cycles", "3") or 3),
                    notes=int(self._one(query, "notes", "5") or 5),
                ))
            if path == "/tasks":
                state = self._one(query, "state") or None
                return self._send(200, {"tasks": queue.list_tasks(conn, state)})
            if path == "/tasks/next":
                return self._send(200, {"task": queue.next_pending(conn)})
            if path == "/notes":
                return self._send(200, {"notes": _rows(
                    db.notes(conn, int(self._one(query, "limit", "10") or 10)))})
            if path == "/metrics":
                return self._send(200, {"metrics": _rows(
                    db.metrics(conn, self._one(query, "name") or None,
                               int(self._one(query, "limit", "50") or 50)))})
            if path == "/events":
                return self._send(200, {"events": _rows(
                    db.events(conn, int(self._one(query, "since", "0") or 0),
                              self._one(query, "kind") or None,
                              int(self._one(query, "limit", "100") or 100)))})
            return self._send(404, {"error": f"no route {path}"})
        finally:
            conn.close()

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path.rstrip("/") or "/"
        conn = self._conn()
        try:
            body = self._body()
            if path == "/claim":
                task = queue.claim(conn, str(body.get("agent") or "unknown"),
                                   int(body.get("lease_seconds") or queue.DEFAULT_LEASE_SECONDS))
                return self._send(200, {"task": task})
            if path == "/complete":
                slug = str(body.get("slug") or "")
                if not slug:
                    return self._send(400, {"error": "slug is required"})
                task = queue.complete(conn, slug, str(body.get("summary") or ""),
                                      str(body.get("status") or "done"))
                return self._send(200, {"task": task})
            if path == "/task":
                slug = str(body.get("slug") or "")
                if not slug:
                    return self._send(400, {"error": "slug is required"})
                task = queue.add_task(
                    conn, slug, str(body.get("title") or slug), str(body.get("spec") or ""),
                    str(body.get("level") or "L3"), body.get("parent_slug"),
                    int(body.get("priority") or 50),
                )
                return self._send(200, {"task": task})
            if path == "/note":
                title = str(body.get("title") or "")
                if not title:
                    return self._send(400, {"error": "title is required"})
                note_id = db.add_note(conn, str(body.get("slug") or title.lower().replace(" ", "-")),
                                      title, str(body.get("body") or ""), body.get("cycle_no"))
                return self._send(200, {"id": note_id})
            if path == "/metric":
                name = str(body.get("name") or "")
                if not name:
                    return self._send(400, {"error": "name is required"})
                metric_id = db.add_metric(
                    conn, name, float(body["value"]), str(body.get("unit") or ""),
                    body.get("n"), body.get("ci_low"), body.get("ci_high"),
                    str(body.get("note") or ""), body.get("cycle_no"),
                )
                return self._send(200, {"id": metric_id})
            return self._send(404, {"error": f"no route {path}"})
        except (ValueError, KeyError) as exc:
            return self._send(400, {"error": str(exc)})
        finally:
            conn.close()


def make_server(db_path: str, host: str = "127.0.0.1", port: int = 8788) -> ThreadingHTTPServer:
    """Build the server without starting it, so a test can bind port 0."""
    handler = type("BoundHandler", (Handler,), {"db_path": db_path})
    httpd = ThreadingHTTPServer((host, port), handler)
    httpd.daemon_threads = True
    return httpd


def serve(db_path: str, host: str = "127.0.0.1", port: int = 8788) -> None:
    httpd = make_server(db_path, host, port)
    actual_host, actual_port = httpd.server_address[:2]
    print(f"vrusha-brain on http://{actual_host}:{actual_port}  (db {db_path})")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
