# commands.py: the front door. The only module that reads the command line, reads today's date, or prints.

import os
import sys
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
from mailroom.plan import dry_run, check_plan
from mailroom.sending import settings_from, is_localhost, is_practice_address, email_body, send_email, fetch_email


def main() -> None:
    """Promise: run the command typed after `uv run mailroom`: subscribers, next-send, check, import, send or send-one."""
    command: str = sys.argv[1]  # "subscribers", "next-send" or "check"

    # Read the optional words: --run-date 2026-11-20, --since-days 30, --since 2026-10-01
    run_date: str = ""
    since_days: str = ""
    since: str = ""
    is_dry_run: bool = False
    from_plan: str = ""
    to: str = ""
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
        if not is_dry_run:  # real sending comes in Step 15
            print("Only a dry run works for now: add --dry-run.")
            sys.exit(2)  # could not even start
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
    if command == "check":
        issue_path: str = sys.argv[2]  # the word after "check": which issue file to check
        problems: list[str] = check_issue(Issue(read_subscribers(issue_path)))
        if problems:  # [] counts as "no": an empty list means no problems
            for problem in problems:
                print(problem)
            sys.exit(1)  # stop here and tell the terminal "failed" (exit code 1)
        print("OK")
        sys.exit(0)  # tell the terminal "passed" (exit code 0)



# Front door: only runs when this file is run directly, not when imported
if __name__ == "__main__":
    main()
