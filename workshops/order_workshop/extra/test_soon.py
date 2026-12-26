"""Run from the project root with python -m unittest extra.test_soon -v"""
from datetime import date, timedelta
import unittest
from order_lab.rules import bucket


class TestSoon(unittest.TestCase):
    def test_window(self):
        today = date(2026, 12, 31)
        for days, label in [(-1, "Overdue"), (0, "Today"), (1, "Soon"),
                            (2, "Soon"), (3, "Upcoming")]:
            with self.subTest(days=days):
                self.assertEqual(bucket(today + timedelta(days=days), today), label)
