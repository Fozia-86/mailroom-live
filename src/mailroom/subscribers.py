# subscribers.py: reading files, counting subscribers, and who joined when

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Subscriber:
    """One subscriber: one row of data/subscribers.csv, with a named field for each column."""

    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: str  # year-first text, e.g. "2026-09-14"
    consent: str  # "" means no consent

    @property
    def full_name(self) -> str:
        """Promise: the first name, one space, then the last name, e.g. "Ayesha Khan"."""
        return self.first_name + " " + self.last_name


def read_subscribers(path: str) -> str:
    """Promise: give back the whole file at `path` as one piece of text."""
    with open(path, encoding="utf-8") as f:
        text: str = f.read()
    return text


def parse_subscribers(text: str) -> list[Subscriber]:
    """Promise: turn the CSV text into one Subscriber per row; the header line and empty lines are skipped.
    This is the ONLY place that knows which column number holds which field."""
    subscribers: list[Subscriber] = []
    for line in text.splitlines():
        columns: list[str] = line.split(",")
        if line and not columns[0] == "first_name":  # skip empty lines and the header line
            subscriber: Subscriber = Subscriber(
                first_name=columns[0],
                last_name=columns[1],
                email=columns[2],
                group=columns[3],
                joined_on=columns[4],
                consent=columns[5],
            )
            subscribers = subscribers + [subscriber]
    return subscribers


def count_emails(subscribers: list[Subscriber]) -> int:
    """Promise: how many subscribers there are (one email each)."""
    return len(subscribers)


def count_group(subscribers: list[Subscriber], group: str) -> int:
    """Promise: count the subscribers whose group equals `group`."""
    count: int = 0
    for subscriber in subscribers:
        if subscriber.group == group:
            count += 1
    return count


def count_consent(subscribers: list[Subscriber]) -> int:
    """Promise: count the subscribers whose consent is not empty."""
    count: int = 0
    for subscriber in subscribers:
        if subscriber.consent:  # "" counts as "no"
            count += 1
    return count


def count_joined_since(subscribers: list[Subscriber], run_date: str, days: int) -> int:
    """Promise: count the subscribers who joined from `days` days before `run_date` up to `run_date`, both ends counted."""
    run: date = date.fromisoformat(run_date)
    cutoff: date = run - timedelta(days=days)  # 2026-11-20 - 30 days = 2026-10-21
    count: int = 0
    for subscriber in subscribers:
        joined: date = date.fromisoformat(subscriber.joined_on)
        if cutoff <= joined and joined <= run:
            count += 1
    return count


def count_joined_between(subscribers: list[Subscriber], since_date: str, run_date: str) -> int:
    """Promise: count the subscribers who joined from `since_date` up to `run_date`, both ends counted."""
    since: date = date.fromisoformat(since_date)
    run: date = date.fromisoformat(run_date)
    count: int = 0
    for subscriber in subscribers:
        joined: date = date.fromisoformat(subscriber.joined_on)
        if since <= joined and joined <= run:
            count += 1
    return count
