# issue.py: check a whole issue against every rule, using the checks in checks.py

from mailroom.checks import check_subject, check_preview, check_greeting, check_link, check_footer


class Issue:
    """One newsletter issue, read once from its text: its subject, preview, body and links."""

    def __init__(self, text: str) -> None:
        """Promise: split the issue text once into subject, preview and body."""
        self.text: str = text  # the whole issue, exactly as read
        self.subject: str = ""  # the words after "Subject:", outer spaces removed; "" if there is none
        self.preview: str = ""  # the words after "Preview:", outer spaces removed; "" if there is none
        self.body: str = ""  # every other line, in order
        for line in text.splitlines():
            label: str = line.split(":")[0]  # the words before the first ":", e.g. "Subject" or "subject"
            if label.lower() == "subject":
                self.subject = line.removeprefix(label + ":").strip()
            if label.lower() == "preview":
                self.preview = line.removeprefix(label + ":").strip()
            if not label.lower() == "subject" and not label.lower() == "preview":
                self.body = self.body + line + "\n"

    @property
    def links(self) -> list[str]:
        """Promise: every web address in the issue (starting https:// or http://), in order."""
        found: list[str] = []
        for line in self.text.splitlines():
            for piece in line.split("("):  # a Markdown link keeps its address inside ( )
                for part in piece.split(")"):
                    for word in part.split(" "):
                        if word.startswith("https://") or word.startswith("http://"):
                            found = found + [word]
        return found

    def personalize(self, first_name: str) -> str:
        """Promise: the body with `first_name` where {{first_name}} was; every other {{...}} stays as it is."""
        return self.body.replace("{{first_name}}", first_name)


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
