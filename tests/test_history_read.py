import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.history import list_runs, save_run


class HistoryReadTests(unittest.TestCase):
    def test_latest_first_and_limit(self):
        summary = dict(total_tests=2, passed_tests=1, pass_rate=0.5,
                       keyword_threshold=0.8)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.sqlite"
            save_run(path, summary, "stored")
            save_run(path, summary, "mock")
            rows = list_runs(path)
            self.assertEqual([row["mode"] for row in rows], ["mock", "stored"])
            self.assertEqual(list_runs(path, 1), rows[:1])
            self.assertEqual(rows[0]["pass_rate"], 0.5)

    def test_missing_database_is_not_created(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.sqlite"
            with self.assertRaises(sqlite3.OperationalError):
                list_runs(path)
            self.assertFalse(path.exists())

    def test_invalid_limits(self):
        for limit in (0, -1, 1001, 1.5, True):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                list_runs("unused.sqlite", limit)
