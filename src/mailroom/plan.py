# plan.py: the send plan. Check the issue first, then write one entry per subscriber to <folder>/plan.json.
# Reading a plan back (check_plan): JSON from a file is outside data, so every entry goes through the PlanEntry model.

import json
import os
from datetime import date

from pydantic import BaseModel, EmailStr, Field, ValidationError

from mailroom.checks import check_issue
from mailroom.issue import Issue
from mailroom.subscribers import Subscriber

COMPANY_ADDRESS: str = "12 Leaf Lane, Portland, OR 97201"  # fills {{company_address}}
UNSUBSCRIBE_URL: str = "https://kettlebird.example/unsubscribe"  # fills {{unsubscribe_url}}


def plan_entry(issue: Issue, subscriber: Subscriber, run_date: str) -> dict[str, str]:
    """Promise: one email for one subscriber: to, subject, the text with every placeholder filled, and the run date
    as ISO text (JSON has no dates)."""
    text: str = issue.personalize(subscriber.first_name)  # {{first_name}} filled
    text = text.replace("{{company_address}}", COMPANY_ADDRESS)
    text = text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)
    return {"to": subscriber.email, "subject": issue.subject or "", "text": text, "run_date": run_date}


def dry_run(issue: Issue, subscribers: list[Subscriber], run_date: str, folder: str) -> list[str]:
    """Promise: check the issue first. If it has problems, give them back and write nothing.
    Otherwise write <folder>/plan.json (formatted JSON, one entry per subscriber, in file order) and give back []."""
    problems: list[str] = check_issue(issue)
    if problems:  # [] counts as "no": any problem stops here, before anything is written
        return problems
    plan: list[dict[str, str]] = [plan_entry(issue, subscriber, run_date) for subscriber in subscribers]
    os.makedirs(folder, exist_ok=True)  # put up the shelf; already there is fine
    with open(folder + "/plan.json", "w", encoding="utf-8") as f:  # "w": a fresh file every run
        f.write(json.dumps(plan, indent=2))  # indent=2: one field per line, so people can read it too
    return []


class PlanEntry(BaseModel):
    """One entry of plan.json, read back from the file. The model checks every field's shape again,
    because the file may have been edited by hand after it was written."""

    to: EmailStr = Field(pattern=r"@example\.com$")  # looks like an email address AND ends in @example.com
    subject: str = Field(min_length=1, max_length=50)  # rule 1 again: not empty, 50 characters or fewer
    text: str
    run_date: date  # the text "2026-12-07" becomes a date again; a date that does not exist is refused


def check_plan(text: str) -> list[str]:
    """Promise: read the JSON text of a plan and check every entry through PlanEntry, in order.
    Give back one problem per refused entry, e.g. "entry 1 ayesha.khan@example.com: subject: ...", or [] if all pass."""
    plan: list[dict[str, str]] = json.loads(text)
    problems: list[str] = []
    number: int = 0
    for entry in plan:
        number += 1  # entry 1 is the first one in the file
        try:
            PlanEntry.model_validate(entry)
        except ValidationError as error:
            first_problem = error.errors()[0]  # the first field the model refused
            field: str = str(first_problem["loc"][0])  # which field, e.g. "subject"
            who: str = entry.get("to", "?")  # who this entry is for
            problems = problems + ["entry " + str(number) + " " + who + ": " + field + ": " + first_problem["msg"]]
    return problems
