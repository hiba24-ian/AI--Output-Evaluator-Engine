"""Optional local history of evaluation runs (aggregate metrics only)."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


def save_run(path: str | Path, summary: dict, mode: str) -> int:
    """Append one run atomically; do not store prompts or credentials."""
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS evaluation_runs (
                id INTEGER PRIMARY KEY,
                created_at TEXT NOT NULL,
                mode TEXT NOT NULL,
                total_tests INTEGER NOT NULL,
                passed_tests INTEGER NOT NULL,
                pass_rate REAL NOT NULL,
                keyword_threshold REAL NOT NULL
            )
        """)
        cursor = connection.execute("""
            INSERT INTO evaluation_runs
                (created_at, mode, total_tests, passed_tests, pass_rate, keyword_threshold)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (datetime.now(timezone.utc).isoformat(), mode,
              summary["total_tests"], summary["passed_tests"],
              summary["pass_rate"], summary["keyword_threshold"]))
        return cursor.lastrowid
