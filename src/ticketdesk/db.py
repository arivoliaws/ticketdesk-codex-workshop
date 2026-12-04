"""SQLite connection and schema management."""
from __future__ import annotations

import sqlite3

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    tier  TEXT NOT NULL DEFAULT 'standard'
);

CREATE TABLE IF NOT EXISTS tickets (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    external_ref TEXT UNIQUE,
    customer_id  INTEGER NOT NULL REFERENCES customers(id),
    subject      TEXT NOT NULL,
    body         TEXT NOT NULL DEFAULT '',
    status       TEXT NOT NULL DEFAULT 'open',
    priority     TEXT NOT NULL DEFAULT 'normal',
    assignee     TEXT,
    created_at   TEXT NOT NULL,
    sla_due_at   TEXT
);
"""


def get_connection(path: str | None = None) -> sqlite3.Connection:
    """Open a connection. Pass ":memory:" for tests."""
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables if they do not exist. Safe to call repeatedly."""
    conn.executescript(SCHEMA)
    conn.commit()
