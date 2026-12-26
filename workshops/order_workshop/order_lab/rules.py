"""Business rules. No database or Frappe imports."""
from datetime import date


class RuleError(ValueError):
    pass


def validate_entry(status, notes, docstatus, order_status, delivered):
    if status not in ("Open", "Closed"):
        raise RuleError("Invalid follow-up status.")
    if status == "Closed" and not (notes or "").strip():
        raise RuleError("Enter an outcome before closing the follow-up.")
    if status == "Open":
        if docstatus != 1:
            raise RuleError("Open follow-ups require a submitted order.")
        if order_status in ("Closed", "On Hold", "Cancelled", "Completed"):
            raise RuleError("This order is inactive.")
        if delivered >= 100:
            raise RuleError("This order has been fully delivered.")


def bucket(due: date, today: date) -> str:
    days = (due - today).days
    if days < 0:
        return "Overdue"
    if days == 0:
        return "Today"
    return "Upcoming"
