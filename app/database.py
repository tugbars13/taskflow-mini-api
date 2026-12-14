"""SQLite connection handling and schema management."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing

DEFAULT_DB_PATH = "taskflow.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    description TEXT,
    priority    TEXT    NOT NULL DEFAULT 'medium'
                CHECK (priority IN ('low', 'medium', 'high')),
    completed   INTEGER NOT NULL DEFAULT 0,
    due_date    TEXT,
    created_at  TEXT    NOT NULL,
    updated_at  TEXT    NOT NULL
);
"""


def get_db_path() -> str:
    """Return the database path, configurable via the TASKFLOW_DB_PATH env var."""
    return os.getenv("TASKFLOW_DB_PATH", DEFAULT_DB_PATH)


def connect(db_path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | None = None) -> None:
    """Create tables if they do not exist yet."""
    with closing(connect(db_path)) as conn:
        conn.executescript(SCHEMA)
        conn.commit()


def get_db() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency that yields a connection per request."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
