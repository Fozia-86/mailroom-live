# dates.py: working out when the newsletter is sent

from datetime import date, timedelta


def next_send(run_date: str) -> str:
    """Promise: give back the first Monday of the month after `run_date`, as year-first text."""
    run: date = date.fromisoformat(run_date)
    year: int = run.year
    month: int = run.month + 1
    if month == 13:  # December rolls over to January of the next year
        month = 1
        year += 1
    day: date = date(year, month, 1)
    while not day.weekday() == 0:  # 0 is Monday
        day = day + timedelta(days=1)
    return day.isoformat()
