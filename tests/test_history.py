import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from main import build_parser
from src.history import save_run


class HistoryTests(unittest.TestCase):
    def test_history_is_opt_in(self):
        self.assertIsNone(build_parser().parse_args([]).history_db)

    def test_runs_persist_without_prompt_data(self):
        summary = dict(total_tests=2, passed_tests=1, pass_rate=0.5,
                       keyword_threshold=0.8, details=[{"prompt": "private"}])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.sqlite"
            self.assertEqual(save_run(path, summary, "stored"), 1)
            self.assertEqual(save_run(path, summary, "mock"), 2)
            with closing(sqlite3.connect(path)) as connection:
                rows = connection.execute(
                    "SELECT mode, total_tests, passed_tests, pass_rate FROM evaluation_runs ORDER BY id"
                ).fetchall()
                self.assertEqual(rows, [("stored", 2, 1, 0.5), ("mock", 2, 1, 0.5)])
                columns = [row[1] for row in connection.execute("PRAGMA table_info(evaluation_runs)")]
                self.assertNotIn("prompt", columns)
                self.assertNotIn("details", columns)
