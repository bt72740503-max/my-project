import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from pomo.storage import FocusRecord, add_record, load_records, summarize


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "stats.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file_returns_empty_list(self):
        self.assertEqual(load_records(self.path), [])

    def test_add_and_load_round_trip(self):
        add_record(25, path=self.path, finished_at=datetime(2026, 1, 2, 9, 30))
        add_record(10, path=self.path, finished_at=datetime(2026, 1, 2, 10, 0))
        records = load_records(self.path)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].minutes, 25)
        self.assertTrue(records[0].finished_at.startswith("2026-01-02T09:30"))

    def test_corrupted_file_is_ignored(self):
        self.path.write_text("not json", encoding="utf-8")
        self.assertEqual(load_records(self.path), [])

    def test_summarize(self):
        records = [
            FocusRecord("2026-01-02T09:30:00", 25),
            FocusRecord("2026-01-02T10:00:00", 15),
            FocusRecord("2026-01-01T08:00:00", 10),
        ]
        summary = summarize(records, today="2026-01-02")
        self.assertEqual(summary["today_sessions"], 2)
        self.assertEqual(summary["today_minutes"], 40.0)
        self.assertEqual(summary["total_sessions"], 3)
        self.assertEqual(summary["total_minutes"], 50.0)


if __name__ == "__main__":
    unittest.main()