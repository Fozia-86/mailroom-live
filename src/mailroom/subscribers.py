# subscribers.py: reading files, counting subscribers, and who joined when

from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class Subscriber(BaseModel):
    """One subscriber: one row of a subscribers CSV. The model checks every field's shape when it is made,
    so data from outside must become a Subscriber before any other code uses it."""

    first_name: str
    last_name: str
    email: EmailStr = Field(pattern=r"@example\.com$")  # must look like an email address AND end in @example.com
    group: Literal["tea-curious", "gift-buyers", "daily-drinkers"]  # only our three groups, spelled exactly
    joined_on: date  # the text "2026-11-02" becomes a date once, here; "21/10/2026" is refused
    consent: str = Field(min_length=1)  # not empty

    @property
    def full_name(self) -> str:
        """Promise: the first name, one space, then the last name, e.g. "Ayesha Khan"."""
        return self.first_name + " " + self.last_name


def read_subscribers(path: str) -> str:
    """Promise: give back the whole file at `path` as one piece of text."""
    with open(path, encoding="utf-8") as f:
        text: str = f.read()
    return text


COLUMNS: str = "first_name,last_name,email,group,joined_on,consent"  # the header line every subscriber CSV must have


def csv_rows(text: str) -> list[dict[str, str]]:
    """Promise: one dict per data row of the CSV text, keyed by column name, plus "line": the row's line number in the file
    (the header is line 1). Empty lines are skipped. A row without exactly 6 columns gives only "line", "first_name"
    and "problem" (e.g. "wrong number of columns: expected 6, found 3"), so the caller can report it and carry on.
    If the header is not exactly COLUMNS, nothing can be read, so it
    raises ValueError("wrong columns: expected ...").
    This is the ONLY place that knows which column number holds which field."""
    rows: list[dict[str, str]] = []
    line_number: int = 0
    for line in text.splitlines():
        line_number += 1
        if line_number == 1:
            if not line == COLUMNS:  # wrong columns: stop everything, with one sentence
                raise ValueError("wrong columns: expected " + COLUMNS)
        else:
            columns: list[str] = line.split(",")
            if line and not len(columns) == 6:  # a short (or long) row: report it with its line, don't crash
                short_row: dict[str, str] = {
                    "line": str(line_number),
                    "first_name": columns[0],
                    "problem": "wrong number of columns: expected 6, found " + str(len(columns)),
                }
                rows = rows + [short_row]
            if line and len(columns) == 6:  # a full row (empty lines are skipped)
                row: dict[str, str] = {
                    "line": str(line_number),
                    "first_name": columns[0],
                    "last_name": columns[1],
                    "email": columns[2],
                    "group": columns[3],
                    "joined_on": columns[4],
                    "consent": columns[5],
                }
                rows = rows + [row]
    return rows


def parse_subscribers(text: str) -> list[Subscriber]:
    """Promise: turn the CSV text into one Subscriber per row, each checked by the model.
    A row of the wrong shape raises ValidationError (use check_signups in signups.py to report bad rows instead)."""
    return [Subscriber.model_validate(row) for row in csv_rows(text)]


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
        if cutoff <= subscriber.joined_on and subscriber.joined_on <= run:
            count += 1
    return count


def count_joined_between(subscribers: list[Subscriber], since_date: str, run_date: str) -> int:
    """Promise: count the subscribers who joined from `since_date` up to `run_date`, both ends counted."""
    since: date = date.fromisoformat(since_date)
    run: date = date.fromisoformat(run_date)
    count: int = 0
    for subscriber in subscribers:
        if since <= subscriber.joined_on and subscriber.joined_on <= run:
            count += 1
    return count
