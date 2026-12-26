"""Try the same business rules without external services."""
from datetime import date, timedelta
import sys
from order_lab.rules import validate_entry, RuleError, bucket
# Windows may default to a legacy code page when output is redirected.
sys.stdout.reconfigure(encoding="utf-8")
day = date.today()
for status, notes, state, delivered in [
    ("Open", "", 0, 0), ("Open", "", 1, 40), ("Open", "", 1, 100),
    ("Closed", "  ", 1, 100), ("Closed", "Delivery confirmed", 1, 100)
]:
    try:
        validate_entry(status, notes, state, "To Deliver", delivered)
        result = "OK"
    except RuleError as exc:
        result = str(exc)
    print(f"{status:6}  docstatus={state}  {delivered:3}%   {result}")
for diff in [-1, 0, 1, 2, 3]:
    due = day + timedelta(days=diff)
    print(due, bucket(due, day))
