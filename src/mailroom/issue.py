# issue.py: one newsletter issue as an object (Issue). Read once, then passed around.


class Issue:
    """One newsletter issue, read once from its text: its subject, preview, body and links."""

    def __init__(self, text: str) -> None:
        """Promise: split the issue text once into subject, preview and body."""
        self.text: str = text  # the whole issue, exactly as read
        self.subject: str | None = None  # the words after "Subject:", outer spaces removed; None: no Subject line
        self.preview: str | None = None  # the words after "Preview:", outer spaces removed; None: no Preview line
        self.body: str = ""  # every other line, in order
        for line in text.splitlines():
            label: str = line.split(":")[0].lower()  # the words before the first ":", any capitals, e.g. "subject"
            is_subject: bool = label == "subject" and self.subject == None  # only the first Subject line counts
            is_preview: bool = label == "preview" and self.preview == None  # only the first Preview line counts
            words: str = line.split(":")[0] + ":"  # the label exactly as written, e.g. "SUBJECT:"
            if is_subject:
                self.subject = line.removeprefix(words).strip()
            if is_preview:
                self.preview = line.removeprefix(words).strip()
            if not is_subject and not is_preview:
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
