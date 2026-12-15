# signups.py: check a file of new sign-ups through the Subscriber model, row by row, and say why a row is refused.
# The model checks the shape of each field. Our own rules, after the model, check the meaning.

from dataclasses import dataclass
from datetime import date

from pydantic import ValidationError

from mailroom.subscribers import Subscriber, csv_rows


@dataclass(frozen=True)
class SignupResult:
    """What the model said about one row: accepted, or rejected with the reason."""

    line: int  # where the row is in the file: the header is line 1
    first_name: str
    accepted: bool
    reason: str  # "" when accepted, e.g. "email: value is not a valid email address: ..." when rejected


def check_signups(text: str, run_date: str) -> list[SignupResult]:
    """Promise: one SignupResult per data row of the CSV text, in file order. A row is accepted only if
    the Subscriber model accepts every field AND it passes our own rules; otherwise it is rejected with the reason.
    Our own rule: a subscriber may not join after `run_date` (joining ON the run date is fine)."""
    run: date = date.fromisoformat(run_date)
    results: list[SignupResult] = []
    for row in csv_rows(text):
        if row.get("problem"):  # csv_rows could not split this row into 6 columns: report it, carry on
            results = results + [SignupResult(int(row["line"]), row["first_name"], False, row["problem"])]
        else:
            try:
                subscriber: Subscriber = Subscriber.model_validate(row)
                if subscriber.joined_on > run:  # our own rule: the model cannot know the run date
                    results = results + [SignupResult(int(row["line"]), subscriber.first_name, False, "joined_on: after the run date " + run_date)]
                else:
                    results = results + [SignupResult(int(row["line"]), subscriber.first_name, True, "")]
            except ValidationError as error:
                first_problem = error.errors()[0]  # the first field the model refused
                field: str = str(first_problem["loc"][0])  # which field, e.g. "email"
                reason: str = field + ": " + first_problem["msg"]  # the model's own words
                results = results + [SignupResult(int(row["line"]), row["first_name"], False, reason)]
    return results


def describe_problem(result: SignupResult) -> str:
    """Promise: one line for the person who owns the file: the line, the name, then the reason,
    e.g. "line 3 Omar: email: value is not a valid email address: ..."."""
    return "line " + str(result.line) + " " + result.first_name + ": " + result.reason
