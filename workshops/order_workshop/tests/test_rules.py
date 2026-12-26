"""No imports from Frappe or network calls."""
from datetime import date, timedelta
import unittest
from order_lab.rules import bucket, RuleError, validate_entry


class TestRules(unittest.TestCase):
    def test_draft(self):
        with self.assertRaises(RuleError):
            validate_entry("Open", "", 0, "Draft", 0)

    def test_cancelled(self):
        with self.assertRaises(RuleError):
            validate_entry("Open", "", 2, "Cancelled", 0)

    def test_partial(self):
        validate_entry("Open", "", 1, "To Deliver", 40)

    def test_delivered(self):
        for n in [100, 101]:
            with self.assertRaises(RuleError):
                validate_entry("Open", "", 1, "To Bill", n)

    def test_hold(self):
        for state in ("On Hold", "Closed", "Completed"):
            with self.assertRaises(RuleError):
                validate_entry("Open", "", 1, state, 0)

    def test_blank(self):
        for value in ("", None, "  \n "):
            with self.assertRaises(RuleError):
                validate_entry("Closed", value, 1, "To Deliver", 0)

    def test_close_after_delivery(self):
        validate_entry("Closed", "Customer confirmed", 1, "Completed", 100)

    def test_invalid_status(self):
        with self.assertRaises(RuleError):
            validate_entry("Maybe", "?", 1, "To Deliver", 0)

    def test_dates(self):
        day = date(2026, 12, 31)
        for delta, expected in [(-1, "Overdue"), (0, "Today"), (3, "Upcoming")]:
            self.assertEqual(bucket(day + timedelta(days=delta), day), expected)
