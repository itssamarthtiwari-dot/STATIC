"""Local SQLite storage for explicitly opted-in memory and folder grants."""
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

from static_core.config import settings

_SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I),
    re.compile(r"\b(?:password|passwd|api[_-]?key|secret|access[_-]?token)\s*[:=]\s*\S+", re.I),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~-]{16,}", re.I),
    re.compile(r"\bsk-[A-Za-z0-9]{24,}\b"),
)


def data_directory() -> Path:
    configured = settings.data_dir
    if configured:
        path = Path(configured).expanduser()
    elif os.name == "nt":
        path = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "STATIC"
    else:
        path = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "STATIC"
    path.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        path.chmod(0o700)
    return path


def connect() -> sqlite3.Connection:
    database = data_directory() / "static.sqlite3"
    connection = sqlite3.connect(database, timeout=5)
    if os.name != "nt":
        database.chmod(0o600)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


def initialize() -> None:
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS allowed_folders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                path TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        db.execute("INSERT OR IGNORE INTO settings(key, value) VALUES('memory_enabled', '0')")


def memory_enabled() -> bool:
    initialize()
    with connect() as db:
        row = db.execute("SELECT value FROM settings WHERE key='memory_enabled'").fetchone()
        return bool(row and row["value"] == "1")


def set_memory_enabled(enabled: bool) -> None:
    initialize()
    with connect() as db:
        db.execute(
            "INSERT INTO settings(key, value) VALUES('memory_enabled', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            ("1" if enabled else "0",),
        )


def save_memory(content: str) -> dict[str, Any]:
    if not memory_enabled():
        raise PermissionError("Enable private memory before saving anything.")
    if any(pattern.search(content) for pattern in _SECRET_PATTERNS):
        raise ValueError(
            "This looks like a password, token, or private key. STATIC will not store credentials."
        )
    with connect() as db:
        cursor = db.execute("INSERT INTO memories(content) VALUES(?)", (content.strip(),))
        db.execute(
            "DELETE FROM memories WHERE id NOT IN "
            "(SELECT id FROM memories ORDER BY id DESC LIMIT 500)"
        )
        row = db.execute(
            "SELECT id, content, created_at FROM memories WHERE id=?",
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row)


def list_memories() -> list[dict[str, Any]]:
    initialize()
    with connect() as db:
        rows = db.execute(
            "SELECT id, content, created_at FROM memories ORDER BY id DESC LIMIT 500"
        ).fetchall()
        return [dict(row) for row in rows]


def update_memory(memory_id: int, content: str) -> bool:
    if any(pattern.search(content) for pattern in _SECRET_PATTERNS):
        raise ValueError(
            "This looks like a password, token, or private key. STATIC will not store credentials."
        )
    initialize()
    with connect() as db:
        cursor = db.execute(
            "UPDATE memories SET content=? WHERE id=?", (content.strip(), memory_id)
        )
        return cursor.rowcount > 0


def delete_memory(memory_id: int) -> bool:
    initialize()
    with connect() as db:
        cursor = db.execute("DELETE FROM memories WHERE id=?", (memory_id,))
        return cursor.rowcount > 0


def clear_memories() -> int:
    initialize()
    with connect() as db:
        cursor = db.execute("DELETE FROM memories")
        return cursor.rowcount


def search_memories(query: str, limit: int = 5) -> list[str]:
    if not memory_enabled():
        return []
    words = [word for word in query.casefold().split() if len(word) > 2][:8]
    if not words:
        return []
    clauses = " OR ".join("LOWER(content) LIKE ?" for _ in words)
    params = [f"%{word}%" for word in words]
    with connect() as db:
        rows = db.execute(
            f"SELECT content FROM memories WHERE {clauses} ORDER BY id DESC LIMIT ?",
            (*params, limit),
        ).fetchall()
    return [row["content"][:1200] for row in rows]


def add_allowed_folder(path: str) -> dict[str, Any]:
    initialize()
    with connect() as db:
        cursor = db.execute("INSERT INTO allowed_folders(path) VALUES(?)", (path,))
        row = db.execute(
            "SELECT id, path, created_at FROM allowed_folders WHERE id=?",
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row)


def list_allowed_folders() -> list[dict[str, Any]]:
    initialize()
    with connect() as db:
        rows = db.execute(
            "SELECT id, path, created_at FROM allowed_folders ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]


def get_allowed_folder(folder_id: int) -> dict[str, Any] | None:
    initialize()
    with connect() as db:
        row = db.execute(
            "SELECT id, path FROM allowed_folders WHERE id=?", (folder_id,)
        ).fetchone()
        return dict(row) if row else None


def remove_allowed_folder(folder_id: int) -> bool:
    initialize()
    with connect() as db:
        cursor = db.execute("DELETE FROM allowed_folders WHERE id=?", (folder_id,))
        return cursor.rowcount > 0
