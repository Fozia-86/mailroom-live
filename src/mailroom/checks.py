# checks.py: one check per rule in docs/email-rules.md, plus check_issue, which runs them all.
# Every check takes an Issue object, so the issue text is split only once (in Issue).

from mailroom.issue import Issue


def check_subject(issue: Issue) -> list[str]:
    """Promise: give back the problems with the Subject line; [] means the subject is fine."""
    if issue.subject == None:  # no line began with "Subject:"
        return ["missing"]
    if not issue.subject:  # "" counts as "no": nothing left, or only spaces
        return ["empty"]
    if len(issue.subject) > 50:  # the rule: 50 characters or fewer
        return ["too long"]
    return []


def check_preview(issue: Issue) -> list[str]:
    """Promise: give back the problems with the Preview line; [] means the preview is fine."""
    if issue.preview == None:  # no line began with "Preview:"
        return ["missing"]
    if not issue.preview:  # "" counts as "no": nothing left, or only spaces
        return ["empty"]
    if len(issue.preview) > 90:  # the rule: 90 characters or fewer
        return ["too long"]
    return []


def check_greeting(issue: Issue) -> list[str]:
    """Promise: give back ["missing greeting"] unless the body greets the reader with {{first_name}}."""
    if "{{first_name}}" in issue.body:
        return []
    return ["missing greeting"]


def check_link(issue: Issue) -> list[str]:
    """Promise: give back the problem with the links; [] means there is exactly one link."""
    if len(issue.links) == 0:
        return ["no link"]
    if len(issue.links) > 1:
        return ["too many links"]
    return []


def check_footer(issue: Issue) -> list[str]:
    """Promise: give back ["missing footer"] unless both footer lines are there."""
    has_because: bool = False
    has_unsubscribe: bool = False
    for line in issue.body.splitlines():
        if line.lower().startswith("you're getting this because"):  # any capitals, like Subject and Preview
            has_because = True
        if "unsubscribe: {{unsubscribe_url}}" in line.lower():  # anywhere in the line, any capitals
            has_unsubscribe = True
    if has_because and has_unsubscribe:
        return []
    return ["missing footer"]  # one problem, whether one footer line is missing or both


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


def check_issue(issue: Issue) -> list[str]:
    """Promise: give back every problem with the issue, in the order of docs/email-rules.md; [] means fine.
    A problem on a real line starts with "line N: " (counting from 1); a missing thing has no number."""
    subject_problems: list[str] = with_line(
        check_subject(issue), "subject", first_line_number(issue.text, "Subject:")
    )
    preview_problems: list[str] = with_line(
        check_preview(issue), "preview", first_line_number(issue.text, "Preview:")
    )
    link_problems: list[str] = check_link(issue)
    if link_problems == ["too many links"]:
        link_problems = ["line " + str(second_link_line_number(issue.text)) + ": too many links"]
    # `+` on lists joins them into one longer list, keeping the order
    return (
        subject_problems
        + preview_problems
        + check_greeting(issue)
        + link_problems
        + check_footer(issue)
    )
