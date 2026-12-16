# plan.py: the send plan. Check the issue first, then write one entry per subscriber to <folder>/plan.json.

import json
import os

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
