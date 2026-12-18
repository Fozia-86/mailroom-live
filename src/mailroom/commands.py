# commands.py: the front door. The only module that reads the command line, reads today's date, or prints.

import asyncio
import os
import sys
import time
from datetime import date

from mailroom.subscribers import (
    Subscriber,
    read_subscribers,
    parse_subscribers,
    count_emails,
    count_group,
    count_consent,
    count_joined_since,
    count_joined_between,
)
from mailroom.dates import next_send
from mailroom.issue import Issue
from mailroom.checks import check_issue
from mailroom.signups import SignupResult, check_signups, describe_problem
from mailroom.plan import dry_run, check_plan, plan_entry
from mailroom.report import SentRecord, sent_records, write_sent, read_sent, sent_per_group, total_sent, failure_lines
from mailroom.bulk import send_plan, check_at_once
from mailroom.retry import send_with_retry, idempotency_key
from mailroom.sending import settings_from, is_localhost, is_practice_address, email_body, send_email, fetch_email
from mailroom.sending import plan_body, send_email_async


def main() -> None:
    """Promise: run the command typed after `uv run mailroom`: subscribers, next-send, check, import, send, send-one
    or report."""
    command: str = sys.argv[1]  # "subscribers", "next-send" or "check"

    # Read the optional words: --run-date 2026-11-20, --since-days 30, --since 2026-10-01
    run_date: str = ""
    since_days: str = ""
    since: str = ""
    is_dry_run: bool = False
    from_plan: str = ""
    to: str = ""
    latency: str = "0"
    at_once: str = "1"
    previous: str = ""
    for word in sys.argv:
        if word == "--dry-run":
            is_dry_run = True
        if previous == "--run-date":
            run_date = word
        if previous == "--since-days":
            since_days = word
        if previous == "--since":
            since = word
        if previous == "--from-plan":
            from_plan = word
        if previous == "--to":
            to = word
        if previous == "--latency":
            latency = word
        if previous == "--at-once":
            at_once = word
        previous = word

    # The ONLY place today's date is read, and only when --run-date was left out
    run_date = run_date or date.today().isoformat()

    # Each command is checked by name, so an unknown command runs nothing
    if command == "next-send":
        print("next send:", next_send(run_date))
    if command == "subscribers":
        subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
        print(count_emails(subscribers), "emails")
        groups: list[str] = ["daily-drinkers", "gift-buyers", "tea-curious"]
        for group in groups:
            print(group + ":", count_group(subscribers, group))
        print("consent:", count_consent(subscribers))
        if since_days:
            days: int = int(since_days)
            print(count_joined_since(subscribers, run_date, days), "joined in the last", days, "days")
        if since:
            print(count_joined_between(subscribers, since, run_date), "joined since", since)
    if command == "import":
        signups_path: str = sys.argv[2]  # the word after "import": which sign-up file to check
        try:
            signups_text: str = read_subscribers(signups_path)
        except FileNotFoundError:  # no file: stop everything, one sentence, no traceback
            print("No file at " + signups_path + ". Check the name and try again.")
            sys.exit(2)  # could not even start
        try:
            results: list[SignupResult] = check_signups(signups_text, run_date)
        except ValueError as error:  # wrong columns: stop everything, one sentence, no traceback
            print(str(error))
            sys.exit(2)  # could not even start
        problem_count: int = 0
        for result in results:
            if result.accepted:
                print("accepted:", result.first_name)
            else:
                print(describe_problem(result))
                problem_count += 1
        if problem_count:  # 0 counts as "no"
            sys.exit(1)  # every row was checked, and problems were found
        sys.exit(0)  # every row was accepted
    if command == "send" and from_plan:  # read a plan back and check it again
        plan_problems: list[str] = check_plan(read_subscribers(from_plan))
        if plan_problems:
            for problem in plan_problems:
                print(problem)
            sys.exit(1)  # every entry was checked, and problems were found
        print("OK")
        sys.exit(0)
    if command == "send":
        send_path: str = sys.argv[2]  # the word after "send": which issue file to send
        if not is_dry_run:  # the real send (Step 17): the whole plan, one by one or several at once
            send_whole_plan(send_path, run_date, float(latency), int(at_once))
        send_issue: Issue = Issue(read_subscribers(send_path))
        everyone: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
        send_problems: list[str] = dry_run(send_issue, everyone, run_date, "outbox")
        if send_problems:  # the issue failed the check: nothing was written
            for problem in send_problems:
                print(problem)
            sys.exit(1)
        print("wrote", len(everyone), "entries to outbox/plan.json")
        sys.exit(0)
    if command == "send-one":
        one_path: str = sys.argv[2]  # the word after "send-one": which issue file to send
        settings: dict[str, str] = settings_from(os.environ.get("RESEND_API_URL"), os.environ.get("RESEND_API_KEY"))
        # The two guards run before any request goes out
        if not is_localhost(settings["url"]):
            print("I only send to a server on localhost, not " + settings["url"] + ".")
            sys.exit(2)
        if not is_practice_address(to):
            print("I only send to @example.com or @resend.dev addresses, not " + to + ".")
            sys.exit(2)
        one_issue: Issue = Issue(read_subscribers(one_path))
        one_problems: list[str] = check_issue(one_issue)
        if one_problems:  # the issue fails the check: nothing is sent
            for problem in one_problems:
                print(problem)
            sys.exit(1)
        sent: dict[str, str] = send_email(settings, email_body(one_issue, to))
        if sent["problem"]:  # each failure on purpose: one plain sentence, no traceback, never retried
            print(sent["problem"])
            if sent["status_code"]:
                sys.exit(1)  # the server answered, and it said no
            sys.exit(2)  # no connection: could not even start
        print("status code:", sent["status_code"])
        print("id:", sent["id"])
        facts: dict[str, str] = fetch_email(settings, sent["id"])
        if facts["problem"]:
            print(facts["problem"])
            sys.exit(1)
        print("status:", facts["status"])
        print("created at:", facts["created_at"])
        sys.exit(0)
    if command == "report":  # what the last send did, read back from outbox/sent.json (Step 19)
        try:
            sent_text: str = read_subscribers("outbox/sent.json")
        except FileNotFoundError:  # no send yet: one sentence, no traceback
            print("No outbox/sent.json yet. Send first with: uv run mailroom send <issue> --run-date YYYY-MM-DD")
            sys.exit(2)  # could not even start
        records: list[SentRecord] = read_sent(sent_text)
        sent_counts: dict[str, int] = sent_per_group(records, parse_subscribers(read_subscribers("data/subscribers.csv")))
        for group_name in sent_counts:
            print(group_name + ":", sent_counts[group_name])
        print("total sent:", total_sent(records))
        failed: list[str] = failure_lines(records)
        if failed:
            for line in failed:
                print("failed:", line)
            sys.exit(1)  # the report found failures
        print("no failures")
        sys.exit(0)
    if command == "check":
        issue_path: str = sys.argv[2]  # the word after "check": which issue file to check
        problems: list[str] = check_issue(Issue(read_subscribers(issue_path)))
        if problems:  # [] counts as "no": an empty list means no problems
            for problem in problems:
                print(problem)
            sys.exit(1)  # stop here and tell the terminal "failed" (exit code 1)
        print("OK")
        sys.exit(0)  # tell the terminal "passed" (exit code 0)


def send_whole_plan(issue_path: str, run_date: str, latency: float, at_once: int) -> None:
    """Promise: check the issue, then send one email per subscriber to the practice server, at most `at_once`
    at the same time, waiting `latency` seconds before each request. Prints how many were sent and how long it took."""
    if check_at_once(at_once):  # 0 windows would hang forever: refuse it before anything is sent
        print(check_at_once(at_once))
        sys.exit(2)
    settings: dict[str, str] = settings_from(os.environ.get("RESEND_API_URL"), os.environ.get("RESEND_API_KEY"))
    if not is_localhost(settings["url"]):  # guard 1, before any request goes out
        print("I only send to a server on localhost, not " + settings["url"] + ".")
        sys.exit(2)
    issue: Issue = Issue(read_subscribers(issue_path))
    problems: list[str] = check_issue(issue)
    if problems:  # the issue fails the check: nothing is sent
        for problem in problems:
            print(problem)
        sys.exit(1)
    everyone: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    entries: list[dict[str, str]] = [plan_entry(issue, subscriber, run_date) for subscriber in everyone]
    for entry in entries:  # guard 2, before any request goes out
        if not is_practice_address(entry["to"]):
            print("I only send to @example.com or @resend.dev addresses, not " + entry["to"] + ".")
            sys.exit(2)

    async def real_send(entry: dict[str, str]) -> dict[str, str]:  # the real worker: talks to the server
        key: str = idempotency_key(issue_path, entry["to"])  # the same email always carries the same key

        async def one_try() -> dict[str, str]:
            return await send_email_async(settings, plan_body(entry), key)

        return await send_with_retry(one_try, asyncio.sleep, 3, 0.1)  # at most 3 tries, waits 0.1 then 0.2

    start: float = time.perf_counter()  # the stopwatch
    results: list[dict[str, str]] = asyncio.run(send_plan(entries, real_send, at_once, latency))
    seconds: float = round(time.perf_counter() - start, 1)
    sent_count: int = 0
    n: int = 0  # results come back in the plan's order, so results[n] belongs to entries[n]
    while n < len(results):
        for line in results[n]["log"].splitlines():  # every retry, so a busy server is never hidden
            print(entries[n]["to"] + ": " + line)
        if results[n]["problem"]:
            print(entries[n]["to"] + ": " + results[n]["problem"])
        else:
            sent_count += 1
        n += 1
    print("sent", sent_count, "of", len(entries), "emails in", seconds, "seconds,", at_once, "at a time")
    write_sent(sent_records(entries, results), "outbox")  # for `mailroom report` (Step 19)
    print("wrote outbox/sent.json")
    if sent_count < len(entries):
        sys.exit(1)
    sys.exit(0)


# Front door: only runs when this file is run directly, not when imported
if __name__ == "__main__":
    main()
