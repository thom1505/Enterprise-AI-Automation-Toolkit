from contextlib import contextmanager
import sqlite3
from datetime import datetime, timezone


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def database(root):
    conn = sqlite3.connect(root / "portal.sqlite3", timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def initialize(root):
    for folder in (root, root / "projects", root / "staging"):
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with database(root) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
          id TEXT PRIMARY KEY, created_at TEXT NOT NULL, organization TEXT NOT NULL,
          email TEXT NOT NULL, service TEXT NOT NULL, description TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS documents (
          id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
          name TEXT NOT NULL, size INTEGER NOT NULL, sha256 TEXT NOT NULL,
          extracted_text TEXT NOT NULL, truncated INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit (
          id INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL,
          action TEXT NOT NULL, project_id TEXT
        );
        CREATE TABLE IF NOT EXISTS staff_sessions (
          token_hash TEXT PRIMARY KEY, subject TEXT NOT NULL, expires INTEGER NOT NULL
        );
        """)


def audit(db, actor, action, project_id=None):
    db.execute("INSERT INTO audit(at,actor,action,project_id) VALUES (?,?,?,?)",
               (timestamp(), actor, action, project_id))
