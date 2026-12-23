import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "pahang_personas", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


class CliTests(unittest.TestCase):
    def test_validate_command_succeeds(self):
        result = run_cli("validate")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK: 3000 rows", result.stdout)

    def test_stats_command_reports_rows(self):
        result = run_cli("stats")
        self.assertEqual(result.returncode, 0, result.stderr)
        stats = json.loads(result.stdout)
        self.assertEqual(stats["rows"], 3000)
        self.assertEqual(stats["unique_uuids"], 3000)
        self.assertGreater(stats["distinct_dialect_terms_used"], 0)

    def test_show_command_returns_json_object(self):
        result = run_cli("show", "--index", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = json.loads(result.stdout)
        self.assertTrue(row["synthetic"])
        self.assertEqual(row["state"], "Pahang")
        self.assertIn("pahang_dialect_terms", row)

    def test_show_unknown_uuid_fails(self):
        result = run_cli("show", "--uuid", "not-a-real-uuid")
        self.assertEqual(result.returncode, 1)
        self.assertIn("UUID not found", result.stderr)


if __name__ == "__main__":
    unittest.main()
