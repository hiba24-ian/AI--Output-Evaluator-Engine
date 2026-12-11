import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class MockCLITests(unittest.TestCase):
    def test_mock_output_changes_evaluation(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            cases = folder / "cases.json"
            fixtures = folder / "fixtures.json"
            report = folder / "report.json"
            cases.write_text(json.dumps([{
                "id": "arabic", "prompt": "مرحبا", "model_output": "wrong",
                "expected_keywords": ["أهلاً"], "min_length": 2
            }]), encoding="utf-8")
            fixtures.write_text(json.dumps({"مرحبا": "أهلاً"}), encoding="utf-8")
            command = [sys.executable, str(root / "main.py"),
                       "--input", str(cases), "--output", str(report)]
            subprocess.run(command, cwd=root, check=True, capture_output=True)
            self.assertEqual(json.loads(report.read_text())["passed_tests"], 0)
            subprocess.run(command + ["--mock-responses", str(fixtures)],
                           cwd=root, check=True, capture_output=True)
            self.assertEqual(json.loads(report.read_text())["passed_tests"], 1)
            self.assertEqual(json.loads(cases.read_text())[0]["model_output"], "wrong")
            fixtures.write_text("{}", encoding="utf-8")
            failed = subprocess.run(command + ["--mock-responses", str(fixtures)],
                                    cwd=root, capture_output=True)
            self.assertEqual(failed.returncode, 1)
