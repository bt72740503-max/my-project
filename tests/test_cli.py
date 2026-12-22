import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from pomo.cli import main


class CliTests(unittest.TestCase):
    def test_stats_json_on_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            stats_file = Path(tmp) / "stats.json"
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(["--stats-file", str(stats_file), "stats", "--json"])
        self.assertEqual(code, 0)
        self.assertIn('"total_sessions": 0', out.getvalue())

    def test_start_rejects_invalid_duration(self):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out):
            from contextlib import redirect_stderr

            with redirect_stderr(err):
                code = main(["start", "--focus", "0"])
        self.assertEqual(code, 2)
        self.assertIn("durations must be positive", err.getvalue())


if __name__ == "__main__":
    unittest.main()