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


def list_runs(path: str | Path, limit: int = 20) -> list[dict]:
    """Read recent aggregate runs, newest first, without creating a database."""
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise ValueError("History limit must be an integer from 1 to 1000.")
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute("""
            SELECT id, created_at, mode, total_tests, passed_tests,
                   pass_rate, keyword_threshold
            FROM evaluation_runs ORDER BY id DESC LIMIT ?
        """, (limit,)).fetchall()
        return [dict(row) for row in rows]
