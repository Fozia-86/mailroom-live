# issue.py: check a whole issue against every rule, using the checks in checks.py

from mailroom.checks import check_subject, check_preview, check_greeting, check_link, check_footer


def first_line_number(issue_text: str, start: str) -> int:
    """Promise: the number (counting from 1) of the first line that starts with `start`, any capitals; 0 if none."""
    number: int = 0
    for line in issue_text.splitlines():
        number += 1  # line 1, line 2, ...
        if line.lower().startswith(start.lower()):
            return number
    return 0


def second_link_line_number(issue_text: str) -> int:
    """Promise: the number (counting from 1) of the line where the second link appears; 0 if there is none."""
    number: int = 0
    links: int = 0
    for line in issue_text.splitlines():
        number += 1
        links += line.count("https://") + line.count("http://")  # the links seen so far, this line included
        if links > 1:
            return number
    return 0


def with_line(problems: list[str], name: str, line_number: int) -> list[str]:
    """Promise: put "line N: " and `name` in front of each problem; "missing" has no line, so no number."""
    labelled: list[str] = []
    for problem in problems:
        if problem == "missing":
            labelled = labelled + [name + " missing"]
        else:
            labelled = labelled + ["line " + str(line_number) + ": " + name + " " + problem]
    return labelled


def check_issue(issue_text: str) -> list[str]:
    """Promise: give back every problem with the issue, in the order of docs/email-rules.md; [] means fine.
    A problem on a real line starts with "line N: " (counting from 1); a missing thing has no number."""
    subject_problems: list[str] = with_line(
        check_subject(issue_text), "subject", first_line_number(issue_text, "Subject:")
    )
    preview_problems: list[str] = with_line(
        check_preview(issue_text), "preview", first_line_number(issue_text, "Preview:")
    )
    link_problems: list[str] = check_link(issue_text)
    if link_problems == ["too many links"]:
        link_problems = ["line " + str(second_link_line_number(issue_text)) + ": too many links"]
    # `+` on lists joins them into one longer list, keeping the order
    return (
        subject_problems
        + preview_problems
        + check_greeting(issue_text)
        + link_problems
        + check_footer(issue_text)
    )
