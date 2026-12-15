# signups.py: check a file of new sign-ups through the Subscriber model, row by row, and say why a row is refused.

from dataclasses import dataclass

from pydantic import ValidationError

from mailroom.subscribers import Subscriber, csv_rows


@dataclass(frozen=True)
class SignupResult:
    """What the model said about one row: accepted, or rejected with the reason."""

    first_name: str
    accepted: bool
    reason: str  # "" when accepted, e.g. "email: value is not a valid email address: ..." when rejected


def check_signups(text: str) -> list[SignupResult]:
    """Promise: one SignupResult per data row of the CSV text, in file order. A row is accepted only if
    the Subscriber model accepts every field; otherwise it is rejected with the first field it refused."""
    results: list[SignupResult] = []
    for row in csv_rows(text):
        try:
            subscriber: Subscriber = Subscriber.model_validate(row)
            results = results + [SignupResult(subscriber.first_name, True, "")]
        except ValidationError as error:
            first_problem = error.errors()[0]  # the first field the model refused
            field: str = str(first_problem["loc"][0])  # which field, e.g. "email"
            reason: str = field + ": " + first_problem["msg"]  # the model's own words
            results = results + [SignupResult(row["first_name"], False, reason)]
    return results
