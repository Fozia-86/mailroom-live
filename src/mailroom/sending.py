# sending.py: talk to the practice mail server. Sending works only against localhost, and only to practice addresses.
# The address and the key come from the environment (the commands module reads them); never write a key in code.

import httpx

from mailroom.issue import Issue
from mailroom.plan import COMPANY_ADDRESS, UNSUBSCRIBE_URL

DEFAULT_URL: str = "http://localhost:4000"  # the practice server on this computer
DEFAULT_KEY: str = "re_practice"  # the practice server never checks the key
SENDER: str = "onboarding@resend.dev"  # the practice sender
STAND_IN_NAME: str = "there"  # a test address has no first name, so the greeting reads "Hi there,"
START_IT: str = "Start it with: npx emulate@0.12.3 start --service resend"


def not_running(url: str) -> str:
    """The sentence for 'nobody answered': it names the address we tried, so a wrong address is easy to spot."""
    return "Nothing answered at " + url + ". Is the practice server running? " + START_IT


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


def describe_refusal(status_code: int, answer: dict[str, str], email_id: str) -> str:
    """Promise: one plain sentence for a refusal. A 401 says the key was refused and what to check; a 404 says the id is unknown;
    a 429 says too many at once, a 503 says the server is busy (both: try again later); any other (e.g. a 422)
    shows the server's own message. A 4xx is never retried: sending the same request again gets the same answer."""
    if status_code == 401:  # the key was refused: say what to fix
        return "The key was refused (401). Check RESEND_API_KEY."
    if status_code == 404:
        return "No email with the id " + email_id + "."
    if status_code == 429:  # the learner's sentence (Step 19 Modify)
        return "Too many emails at once (429). Try again later, or send fewer with --at-once."
    if status_code == 503:  # the learner's sentence (Step 19 Modify)
        return "The server is busy right now (503). Try again later."
    return answer.get("message", "The server answered " + str(status_code) + ".")


def send_email(settings: dict[str, str], body: dict[str, str]) -> dict[str, str]:
    """Promise: POST the body to <url>/emails with the key as a Bearer header, exactly once (never retried).
    Gives back the status code (as text), the new email's id, and "problem": "" when it worked, otherwise one plain
    sentence: the server's refusal, or not_running(url) when there is no connection (then the status code is "").
    Both guards must be checked by the caller before this is called."""
    try:
        response: httpx.Response = httpx.post(
            settings["url"] + "/emails",
            headers={"Authorization": "Bearer " + settings["key"]},
            json=body,
        )
    except httpx.ConnectError:  # nobody answered: the server is not running
        return {"status_code": "", "id": "", "problem": not_running(settings["url"])}
    return result_of(response)


def result_of(response: httpx.Response) -> dict[str, str]:
    """Promise: the status code (as text), the new email's id, and "problem": "" when it worked,
    otherwise the server's refusal as one plain sentence (never retried)."""
    answer: dict[str, str] = {}
    try:
        answer = response.json()
    except ValueError:  # the body is not JSON (e.g. a busy server's web page): go on with the status code alone
        answer = {}
    problem: str = ""
    if response.status_code >= 400:  # the server said no: handle it on purpose, never retry
        problem = describe_refusal(response.status_code, answer, "")
    return {"status_code": str(response.status_code), "id": answer.get("id", ""), "problem": problem}


def plan_body(entry: dict[str, str]) -> dict[str, str]:
    """Promise: the request body for one plan entry: our practice sender, plus the entry's to, subject and text."""
    return {"from": SENDER, "to": entry["to"], "subject": entry["subject"], "text": entry["text"]}


async def send_email_async(
    settings: dict[str, str], body: dict[str, str], key: str, transport: httpx.AsyncBaseTransport | None = None
) -> dict[str, str]:
    """Promise: one try of the same POST as send_email, with the idempotency key as a header (so a retry with the same
    key never sends the email twice), and a 10-second deadline. It can wait together with other sends (await it).
    No connection, no answer in time, or a connection that drops gives status_code "". `transport` is only for tests
    (a fake network); left out, the real network is used. Both guards must be checked by the caller."""
    try:
        async with httpx.AsyncClient(timeout=10, transport=transport) as client:  # every call has a deadline
            response: httpx.Response = await client.post(
                settings["url"] + "/emails",
                headers={"Authorization": "Bearer " + settings["key"], "Idempotency-Key": key},
                json=body,
            )
    except httpx.ConnectError:  # nobody answered: the server is not running
        return {"status_code": "", "id": "", "problem": not_running(settings["url"])}
    except httpx.TimeoutException:  # no answer before the deadline
        return {"status_code": "", "id": "", "problem": "No answer from " + settings["url"] + " within 10 seconds."}
    except httpx.TransportError:  # any other network failure, e.g. the line dropped after the email went out
        problem: str = "The connection to " + settings["url"] + " dropped before the answer came."
        return {"status_code": "", "id": "", "problem": problem}
    return result_of(response)


def email_facts(answer: dict[str, str]) -> dict[str, str]:
    """Promise: from the server's answer about one email, only its status and when it was created,
    both exactly as the server wrote them (created_at is ISO text in UTC, e.g. "2026-12-16T08:17:18.630Z")."""
    return {"status": answer.get("status", ""), "created_at": answer.get("created_at", "")}


def fetch_email(settings: dict[str, str], email_id: str) -> dict[str, str]:
    """Promise: GET <url>/emails/<id> once and give back its status and created_at, plus "problem": "" when it worked,
    otherwise one plain sentence (a 404 says the id is unknown; no connection gives not_running(url))."""
    try:
        response: httpx.Response = httpx.get(
            settings["url"] + "/emails/" + email_id,
            headers={"Authorization": "Bearer " + settings["key"]},
        )
    except httpx.ConnectError:
        return {"status": "", "created_at": "", "problem": not_running(settings["url"])}
    answer: dict[str, str] = response.json()
    facts: dict[str, str] = email_facts(answer)
    problem: str = ""
    if response.status_code >= 400:
        problem = describe_refusal(response.status_code, answer, email_id)
    return {"status": facts["status"], "created_at": facts["created_at"], "problem": problem}
