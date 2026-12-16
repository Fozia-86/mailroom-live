# retry.py: try a send again, but only when trying again can help, and give every email an idempotency key so a
# retry can never send it twice. Like bulk.py, it is handed its workers (one try, and how to wait), so tests can
# hand it fake ones that need no server and never really wait.

from collections.abc import Awaitable, Callable

Attempt = Callable[[], Awaitable[dict[str, str]]]  # one try: gives back status_code ("" = no connection), id, problem
Sleep = Callable[[float], Awaitable[None]]  # how to wait (the real one is asyncio.sleep)


def worth_retrying(status_code: str) -> bool:
    """Promise: True only when trying again can succeed later: no connection or no answer in time (""), 429, or a 5xx.
    A 4xx is the server's final answer, so it is never retried."""
    if status_code == "" or status_code == "429":
        return True
    return int(status_code) >= 500


async def send_with_retry(attempt: Attempt, sleep: Sleep, tries: int, first_wait: float) -> dict[str, str]:
    """Promise: call `attempt` at most `tries` times, waiting `first_wait` seconds before the 2nd try and double that
    before each next one. Stops at once on success or a 4xx. Gives back the last result, plus "tries" (as text) and
    "log": one line per retry ("try 2 after waiting 0.1 seconds"), "" when there was no retry."""
    result: dict[str, str] = await attempt()
    done: int = 1
    wait: float = first_wait
    log: str = ""  # one line per retry, e.g. "try 2 after waiting 0.1 seconds"
    while done < tries and worth_retrying(result["status_code"]):
        await sleep(wait)  # wait first: a busy server needs a moment
        done += 1
        log = log + "try " + str(done) + " after waiting " + str(wait) + " seconds\n"
        wait = wait * 2  # the next wait is double
        result = await attempt()
    result["tries"] = str(done)
    result["log"] = log
    return result


def idempotency_key(issue_path: str, to: str) -> str:
    """Promise: the same issue and recipient always give the same key: the issue's file name without its folder
    and ".md", a "/", then the recipient ("issues/issue-01.md" + "ayesha@example.com" -> "issue-01/ayesha@example.com")."""
    parts: list[str] = issue_path.split("/")
    name: str = parts[len(parts) - 1].removesuffix(".md")  # the last part: "issue-01.md" -> "issue-01"
    return name + "/" + to
