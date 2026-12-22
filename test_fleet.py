import sqlite3
import unittest
from fleet import assign, demo, snapshot


class TimelineTests(unittest.TestCase):
    def setUp(self):
        self.db = demo()
        self.addCleanup(self.db.close)

    def test_plate_reuse_preserves_history(self):
        self.assertEqual(snapshot(self.db, "2025-03-31"), [("DEMO-A", "TEST-01", "Shuttle")])
        self.assertEqual(snapshot(self.db, "2025-04-01"), [
            ("DEMO-A", "TEST-02", "Workshop"), ("DEMO-B", "TEST-01", "Delivery")])

    def test_release_day(self):
        self.assertEqual(snapshot(self.db, "2025-04-08")[0][2], "Shuttle")

    def test_no_future_records(self):
        self.assertEqual(snapshot(self.db, "2024-12-31"), [])

    def test_conflicts_and_invalid_ranges(self):
        for plate, start, stop in [
            ("TEST-01", "2025-03-10", "2025-03-11"),
            ("TEST-03", "2025-03-10", None),
            ("TEST-03", "2025-04-02", "2025-04-03"),
            ("TEST-03", "2024-12-20", "2024-12-20"),
            ("TEST-03", "2024-12-20", "2024-12-01"),
        ]:
            with self.subTest(plate=plate, start=start, stop=stop):
                with self.assertRaises(sqlite3.IntegrityError):
                    assign(self.db, "DEMO-B", plate, "Shuttle", start, stop)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            snapshot(self.db, "2025-02-30")

    def test_unknown_vehicle(self):
        with self.assertRaises(sqlite3.IntegrityError):
            assign(self.db, "UNKNOWN", "TEST-04", "Shuttle", "2025-03-10")

    def test_history_is_preserved(self):
        for sql in ["DELETE FROM assignment", "UPDATE assignment SET plate='TEST-03'"]:
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql)
