import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from monitor.checks import duplicates, freshness, null_rate, row_count
from monitor.db import Database


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.db.execute("CREATE TABLE t (id INTEGER, v TEXT, ts TEXT)")
        old = (datetime.now() - timedelta(hours=5)).isoformat()
        for i, v in [(1, "a"), (2, None), (2, "c")]:
            self.db.execute("INSERT INTO t VALUES (?,?,?)", (i, v, old))

    def test_freshness_fails_on_old_data(self):
        self.assertEqual(freshness(self.db, "t", {"max_age_minutes": 60}, "ts")["status"], "FAIL")

    def test_freshness_passes_on_recent_data(self):
        self.assertEqual(freshness(self.db, "t", {"max_age_minutes": 600}, "ts")["status"], "PASS")

    def test_row_count(self):
        self.assertEqual(row_count(self.db, "t", {"min_rows": 3})["status"], "PASS")
        self.assertEqual(row_count(self.db, "t", {"min_rows": 4})["status"], "FAIL")

    def test_null_rate(self):
        self.assertEqual(null_rate(self.db, "t", {"column": "v", "max_rate": 0.5})["status"], "PASS")
        self.assertEqual(null_rate(self.db, "t", {"column": "v", "max_rate": 0.1})["status"], "FAIL")

    def test_duplicates(self):
        self.assertEqual(duplicates(self.db, "t", {"column": "id"})["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
