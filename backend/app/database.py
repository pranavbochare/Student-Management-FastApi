"""Database connection and initialisation."""
import sqlite3
from collections.abc import Iterator

from . import config
from .security import hash_password


def connect() -> sqlite3.Connection:
    # FastAPI may run a dependency and its endpoint on different worker threads.
    conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db() -> Iterator[sqlite3.Connection]:
    """One connection per request, always closed afterwards."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    is_new = not config.DB_PATH.exists()
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = connect()
    try:
        conn.executescript(config.SCHEMA_FILE.read_text(encoding="utf-8"))
        if is_new and config.LOAD_SAMPLE_DATA:
            conn.executescript(config.SEED_FILE.read_text(encoding="utf-8"))
        for username, password, role in config.DEMO_USERS:
            conn.execute(
                "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, hash_password(password), role),
            )
        conn.commit()
    finally:
        conn.close()
