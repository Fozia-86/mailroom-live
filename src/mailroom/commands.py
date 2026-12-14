# commands.py: the front door. The only module that reads the command line, reads today's date, or prints.

import sys
from datetime import date

from mailroom.subscribers import (
    read_subscribers,
    count_emails,
    count_group,
    count_consent,
    count_joined_since,
    count_joined_between,
)
from mailroom.dates import next_send
from mailroom.issue import check_issue


def main() -> None:
    """Promise: run the command typed after `uv run mailroom`: subscribers, next-send or check."""
    command: str = sys.argv[1]  # "subscribers", "next-send" or "check"

    # Read the optional words: --run-date 2026-11-20, --since-days 30, --since 2026-10-01
    run_date: str = ""
    since_days: str = ""
    since: str = ""
    previous: str = ""
    for word in sys.argv:
        if previous == "--run-date":
            run_date = word
        if previous == "--since-days":
            since_days = word
        if previous == "--since":
            since = word
        previous = word

    # The ONLY place today's date is read, and only when --run-date was left out
    run_date = run_date or date.today().isoformat()

    # Each command is checked by name, so an unknown command runs nothing
    if command == "next-send":
        print("next send:", next_send(run_date))
    if command == "subscribers":
        text: str = read_subscribers("data/subscribers.csv")
        print(count_emails(text), "emails")
        groups: list[str] = ["daily-drinkers", "gift-buyers", "tea-curious"]
        for group in groups:
            print(group + ":", count_group(text, group))
        print("consent:", count_consent(text))
        if since_days:
            days: int = int(since_days)
            print(count_joined_since(text, run_date, days), "joined in the last", days, "days")
        if since:
            print(count_joined_between(text, since, run_date), "joined since", since)
    if command == "check":
        issue_path: str = sys.argv[2]  # the word after "check": which issue file to check
        problems: list[str] = check_issue(read_subscribers(issue_path))
        if problems:  # [] counts as "no": an empty list means no problems
            for problem in problems:
                print(problem)
            sys.exit(1)  # stop here and tell the terminal "failed" (exit code 1)
        print("OK")
        sys.exit(0)  # tell the terminal "passed" (exit code 0)



# Front door: only runs when this file is run directly, not when imported
if __name__ == "__main__":
    main()
