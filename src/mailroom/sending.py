# sending.py: talk to the practice mail server. Sending works only against localhost, and only to practice addresses.
# The address and the key come from the environment (the commands module reads them); never write a key in code.

import httpx

from mailroom.issue import Issue
from mailroom.plan import COMPANY_ADDRESS, UNSUBSCRIBE_URL

DEFAULT_URL: str = "http://localhost:4000"  # the practice server on this computer
DEFAULT_KEY: str = "re_practice"  # the practice server never checks the key
SENDER: str = "onboarding@resend.dev"  # the practice sender
STAND_IN_NAME: str = "there"  # a test address has no first name, so the greeting reads "Hi there,"


def settings_from(url: str | None, key: str | None) -> dict[str, str]:
    """Promise: the server's address and the key, from RESEND_API_URL and RESEND_API_KEY (passed in);
    whatever is missing gets the practice default."""
    return {"url": url or DEFAULT_URL, "key": key or DEFAULT_KEY}


def is_localhost(url: str) -> bool:
    """Promise: True only for a server on this computer: http://localhost or http://localhost:<port>.
    An address with an @ is refused: everything before the @ is only a user name, so the real server is after it."""
    if "@" in url:
        return False
    return url == "http://localhost" or url.startswith("http://localhost:")


def is_practice_address(to: str) -> bool:
    """Promise: True only for an address that ends in @example.com or @resend.dev."""
    return to.endswith("@example.com") or to.endswith("@resend.dev")


def email_body(issue: Issue, to: str) -> dict[str, str]:
    """Promise: the JSON body for POST /emails: from, to, the issue's subject, and its text with every placeholder filled."""
    text: str = issue.personalize(STAND_IN_NAME)
    text = text.replace("{{company_address}}", COMPANY_ADDRESS)
    text = text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)
    return {"from": SENDER, "to": to, "subject": issue.subject or "", "text": text}


def send_email(settings: dict[str, str], body: dict[str, str]) -> dict[str, str]:
    """Promise: POST the body to <url>/emails with the key as a Bearer header. Gives back the status code (as text)
    and the new email's id. Both guards must be checked by the caller before this is called."""
    response: httpx.Response = httpx.post(
        settings["url"] + "/emails",
        headers={"Authorization": "Bearer " + settings["key"]},
        json=body,
    )
    answer: dict[str, str] = response.json()
    return {"status_code": str(response.status_code), "id": answer.get("id", "")}


def email_facts(answer: dict[str, str]) -> dict[str, str]:
    """Promise: from the server's answer about one email, only its status and when it was created,
    both exactly as the server wrote them (created_at is ISO text in UTC, e.g. "2026-12-16T08:17:18.630Z")."""
    return {"status": answer.get("status", ""), "created_at": answer.get("created_at", "")}


def fetch_email(settings: dict[str, str], email_id: str) -> dict[str, str]:
    """Promise: GET <url>/emails/<id> and give back what the server says about that email: its status and created_at."""
    response: httpx.Response = httpx.get(
        settings["url"] + "/emails/" + email_id,
        headers={"Authorization": "Bearer " + settings["key"]},
    )
    answer: dict[str, str] = response.json()
    return email_facts(answer)
