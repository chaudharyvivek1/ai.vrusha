-- The brain's schema.
--
-- Four rules are enforced here rather than remembered in a document:
--
-- 1. **No hard delete.** Every table that holds a record carries `deleted_at`.
--    Nothing in this schema is ever removed; a deleted row stays, marked, and
--    `restore()` can bring it back. An hourly agent that deletes something the
--    next hour needed has destroyed a fact, and a fact is not recoverable from
--    a log that also lost it.
--
-- 2. **The same bytes are stored once.** `blobs` is keyed by SHA-256, so storing
--    the same document twice costs one row and bumps `refs`. That is the
--    "no duplicate data" rule, expressed as a primary key instead of a habit.
--
-- 3. **An address is never silently re-pointed.** `addresses.addr` is a primary
--    key pointing at one blob. Writing the same address with different bytes
--    raises instead of overwriting, because a citation that quietly changed what
--    it cites is worse than a failure.
--
-- 4. **Every measurement carries its interval.** `metrics` has `n`, `ci_low` and
--    `ci_high` as columns, so a bare number with no sample size is a thing the
--    writer has to leave empty on purpose, not a thing they forget.

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- Small key/value store: the goal, the schema version, the last drive sync.
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- One row per hourly run. `cycle_no` is dense and monotonic, so "the last three
-- hours" is an indexed range and not a timestamp comparison.
CREATE TABLE IF NOT EXISTS cycles (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_no   INTEGER NOT NULL UNIQUE,
    agent      TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at   TEXT,
    status     TEXT NOT NULL DEFAULT 'running',   -- running | done | failed | abandoned
    summary    TEXT NOT NULL DEFAULT '',
    deleted_at TEXT
);

-- The work queue. A task is claimed with a lease, not with a boolean, because an
-- agent that dies mid-task must not hold the task forever.
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    slug        TEXT NOT NULL UNIQUE,
    title       TEXT NOT NULL,
    spec        TEXT NOT NULL DEFAULT '',
    level       TEXT NOT NULL DEFAULT 'L3',       -- L1 super | L2 admin | L3 parent | L4 sub
    parent_slug TEXT,
    state       TEXT NOT NULL DEFAULT 'pending',  -- pending | active | done | failed | blocked
    priority    INTEGER NOT NULL DEFAULT 50,      -- 0..100, higher runs first
    attempts    INTEGER NOT NULL DEFAULT 0,
    owner       TEXT,
    lease_until TEXT,
    result      TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL,
    deleted_at  TEXT
);

CREATE INDEX IF NOT EXISTS idx_tasks_ready ON tasks (state, priority DESC, id);

-- Append-only journal. No `deleted_at`, on purpose: an event is a thing that
-- happened, and history is not editable.
CREATE TABLE IF NOT EXISTS events (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_no INTEGER,
    ts       TEXT NOT NULL,
    kind     TEXT NOT NULL,                        -- finding | decision | error | progress | note
    subject  TEXT NOT NULL DEFAULT '',
    body     TEXT NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_events_cycle ON events (cycle_no, id);
CREATE INDEX IF NOT EXISTS idx_events_kind ON events (kind, id);

-- Handoff notes: the first thing the next hour reads. A note that is not written
-- here did not survive the hour.
CREATE TABLE IF NOT EXISTS notes (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_no   INTEGER,
    slug       TEXT NOT NULL,
    title      TEXT NOT NULL,
    body       TEXT NOT NULL,
    created_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_notes_recent ON notes (id DESC);

-- Content-addressed storage. One row per distinct byte-string, forever.
CREATE TABLE IF NOT EXISTS blobs (
    sha256     TEXT PRIMARY KEY,
    bytes      INTEGER NOT NULL,
    kind       TEXT NOT NULL DEFAULT 'blob',
    first_seen TEXT NOT NULL,
    refs       INTEGER NOT NULL DEFAULT 1,
    deleted_at TEXT
);

-- The address registry. A stable name for a set of bytes, reused rather than
-- duplicated: the same address always resolves to the same blob.
CREATE TABLE IF NOT EXISTS addresses (
    addr       TEXT PRIMARY KEY,
    sha256     TEXT NOT NULL REFERENCES blobs (sha256),
    kind       TEXT NOT NULL DEFAULT 'blob',
    label      TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_addresses_blob ON addresses (sha256);

-- Measurements. A number without its interval is not a result.
CREATE TABLE IF NOT EXISTS metrics (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_no   INTEGER,
    name       TEXT NOT NULL,
    value      REAL NOT NULL,
    unit       TEXT NOT NULL DEFAULT '',
    n          INTEGER,
    ci_low     REAL,
    ci_high    REAL,
    note       TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_metrics_name ON metrics (name, id DESC);

-- What has already been tried on a task, and what it cost.
--
-- This table exists because "the task failed" is not actionable and "we tried
-- three ways and here is why each one died" is. A task retried with the same
-- approach is not a retry, it is the same failure again — and the hour that
-- repeats a dead end is the hour that was wasted.
--
-- A failed approach is recorded, never deleted. Six months from now the question
-- "did we try Rust and reject it?" has an answer with a reason attached.
CREATE TABLE IF NOT EXISTS approaches (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    task_slug  TEXT NOT NULL,
    approach   TEXT NOT NULL,                   -- what was tried, in one line
    verdict    TEXT NOT NULL DEFAULT 'trying',  -- trying | worked | failed | abandoned
    why        TEXT NOT NULL DEFAULT '',        -- the reason, not the excuse
    cycle_no   INTEGER,
    created_at TEXT NOT NULL,
    deleted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_approaches_task ON approaches (task_slug, id DESC);
