import sqlite3
from datetime import datetime, timezone
from app.config import DATABASE_PATH

def _connect():
    db = sqlite3.connect(DATABASE_PATH, timeout=10)
    db.execute("PRAGMA journal_mode=WAL")
    return db

def init_db():
    with _connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_messages_user_id_id ON messages(user_id, id)")

def save_exchange(user_id: str, user_message: str, assistant_message: str):
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as db:
        db.executemany(
            "INSERT INTO messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            [(user_id, "user", user_message, now), (user_id, "assistant", assistant_message, now)],
        )

def get_recent_messages(user_id: str, limit: int):
    with _connect() as db:
        rows = db.execute(
            "SELECT role, content FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [{"role": role, "content": content} for role, content in reversed(rows)]
