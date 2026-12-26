"""Replace only bucket in rules.py with this function."""
from datetime import date

def bucket(due: date, today: date) -> str:
    days = (due - today).days
    if days < 0:
        return "Overdue"
    if days == 0:
        return "Today"
    if days <= 2:
        return "Soon"
    return "Upcoming"
