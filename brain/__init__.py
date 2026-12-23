"""The brain: durable state for an agent that forgets everything each hour.

An hourly run starts with no conversation, no variables and no memory. Everything
it needs to continue the work of the previous hour therefore has to be *on disk*
and *in git*, in a shape that survives a fresh sandbox. That is this package.

    db.py       one SQLite file · no hard deletes · content-addressed blobs ·
                an address registry that is never silently re-pointed
    queue.py    the task queue · claim with a lease, so a dead hour cannot hold
                a task forever
    cycle.py    one row per hour, and `handoff()` — the bundle the next hour reads
    api.py      the JSON server in front of the store (stdlib http.server)
    export.py   the JSON snapshot that gets committed and pushed to Drive
    cli.py      `python -m brain <verb>`

The five properties, and where each is enforced:

| property | enforced by |
|---|---|
| no data is ever hard-deleted | `db.soft_delete`, and no delete function exists |
| the same bytes are stored once | `blobs.sha256` is the primary key |
| an address is never re-pointed | `db.put_address` raises `AddressConflict` |
| a dead hour cannot hold a task | `queue.claim` expires leases |
| every number carries its interval | `metrics.n`, `ci_low`, `ci_high` are columns |
"""
from __future__ import annotations

__version__ = "0.1.0"

from . import api, cycle, db, export, queue  # noqa: F401

__all__ = ["api", "cycle", "db", "export", "queue", "__version__"]
