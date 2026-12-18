# report.py: what happened in a send. The send writes <folder>/sent.json (each email's id, recipient and status);
# the report reads it back through the SentRecord model (JSON from a file is outside data) and counts per group.

import json
import os
from typing import Literal

from pydantic import BaseModel

from mailroom.subscribers import Subscriber

GROUPS: list[str] = ["tea-curious", "gift-buyers", "daily-drinkers"]  # the report always lists all three, in this order


def sent_records(entries: list[dict[str, str]], results: list[dict[str, str]]) -> list[dict[str, str]]:
    """Promise: one record per email, in the plan's order: its id, its recipient ("to") and its status,
    "sent" when the send gave no problem, otherwise "failed" plus its "problem" (the reason, in plain words).
    results[n] belongs to entries[n]."""
    records: list[dict[str, str]] = []
    n: int = 0
    while n < len(entries):
        record: dict[str, str] = {"id": results[n]["id"], "to": entries[n]["to"], "status": "sent"}
        if results[n]["problem"]:  # any problem text means this email did not go out
            record["status"] = "failed"
            record["problem"] = results[n]["problem"]  # why, so the report can say it
        records = records + [record]
        n += 1
    return records


def write_sent(records: list[dict[str, str]], folder: str) -> None:
    """Promise: write the records to <folder>/sent.json as formatted JSON (a fresh file every run)."""
    os.makedirs(folder, exist_ok=True)  # put up the shelf; already there is fine
    with open(folder + "/sent.json", "w", encoding="utf-8") as f:
        f.write(json.dumps(records, indent=2))


class SentRecord(BaseModel):
    """One record of sent.json, read back from the file: the model checks its shape again."""

    id: str
    to: str
    status: Literal["sent", "failed"]  # only these two exact values
    problem: str = ""  # the reason a failed email did not go out; a sent one has none


def read_sent(text: str) -> list[SentRecord]:
    """Promise: the JSON text of sent.json, every record checked through SentRecord, in file order.
    A record of the wrong shape raises pydantic's ValidationError."""
    data: list[dict[str, str]] = json.loads(text)
    return [SentRecord.model_validate(record) for record in data]


def sent_per_group(records: list[SentRecord], subscribers: list[Subscriber]) -> dict[str, int]:
    """Promise: how many emails each group got (status "sent" only), with all three groups, 0 when none.
    A recipient's group is looked up by email address in the subscribers."""
    group_of: dict[str, str] = {}  # email address -> group
    for subscriber in subscribers:
        group_of[subscriber.email] = subscriber.group
    counts: dict[str, int] = {}
    for group in GROUPS:
        counts[group] = 0
    for record in records:
        if record.status == "sent":
            their_group: str = group_of.get(record.to, "unknown")  # someone not in the file still gets counted, as "unknown"
            counts[their_group] = counts.get(their_group, 0) + 1
    return counts


def failed_recipients(records: list[SentRecord]) -> list[str]:
    """Promise: the recipients whose status is "failed", in file order; [] when there are none."""
    return [record.to for record in records if record.status == "failed"]


def total_sent(records: list[SentRecord]) -> int:
    """Promise: how many records have the status "sent"."""
    return len([record for record in records if record.status == "sent"])


def failure_lines(records: list[SentRecord]) -> list[str]:
    """Promise: one line per failed email, in file order: "<address>: <reason>"; [] when there are none."""
    return [record.to + ": " + record.problem for record in records if record.status == "failed"]
