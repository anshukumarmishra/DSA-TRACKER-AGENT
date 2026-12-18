import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone

from schemas import ProblemLog


DB_PATH = "dsa_tracker.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(get_connection()) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS problems (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    language TEXT NOT NULL,
                    status TEXT NOT NULL,
                    time_minutes INTEGER,
                    notes TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    next_revision_date TEXT
                )
                """
            )


def insert_problem(user_id: str, log: ProblemLog) -> int:
    now = datetime.now(timezone.utc)
    timestamp = now.isoformat(timespec="seconds")
    next_revision_date = (
        (now.date() + timedelta(days=3)).isoformat()
        if log.status == "Need Revision"
        else None
    )

    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO problems (
                    user_id, title, topic, difficulty, language,
                    status, time_minutes, notes,
                    created_at, updated_at, next_revision_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    log.title,
                    log.topic,
                    log.difficulty,
                    log.language,
                    log.status,
                    log.time_minutes,
                    log.notes,
                    timestamp,
                    timestamp,
                    next_revision_date,
                ),
            )
            return cursor.lastrowid


def get_weak_topics(user_id: str) -> list[dict]:
    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT
                topic,
                COUNT(*) AS struggle_count,
                ROUND(AVG(time_minutes), 1) AS avg_time_minutes
            FROM problems
            WHERE user_id = ?
              AND status IN ('Need Revision', 'Attempted')
            GROUP BY topic
            ORDER BY struggle_count DESC, avg_time_minutes DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def list_due_revisions(user_id: str) -> list[dict]:
    today = datetime.now(timezone.utc).date().isoformat()

    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT
                id, title, topic, difficulty, language, status,
                time_minutes, notes, next_revision_date
            FROM problems
            WHERE user_id = ?
              AND status = 'Need Revision'
              AND (next_revision_date IS NULL OR next_revision_date <= ?)
            ORDER BY next_revision_date ASC
            """,
            (user_id, today),
        ).fetchall()
        return [dict(row) for row in rows]
