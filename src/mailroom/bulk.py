# bulk.py: send the whole plan, at most `at_once` at the same time. It never prints and never talks to the server
# itself: it is handed a sender (a "worker"), so the tests can hand it a fake one that needs no server.

import asyncio
from collections.abc import Awaitable, Callable

# A sender takes one plan entry and gives back the result of sending it (await it to get the result)
Sender = Callable[[dict[str, str]], Awaitable[dict[str, str]]]


async def send_through_door(entry: dict[str, str], send: Sender, door: asyncio.Semaphore, latency: float) -> dict[str, str]:
    """Promise: wait for a free window, wait `latency` seconds (it stands in for the internet), then send one entry."""
    async with door:  # at most `at_once` entries are inside here at the same time
        await asyncio.sleep(latency)
        return await send(entry)


async def send_plan(entries: list[dict[str, str]], send: Sender, at_once: int, latency: float) -> list[dict[str, str]]:
    """Promise: send every entry with `send`, never more than `at_once` at the same time (1 = one by one),
    and give back one result per entry, in the plan's order."""
    door: asyncio.Semaphore = asyncio.Semaphore(at_once)  # `at_once` windows
    return await asyncio.gather(*[send_through_door(entry, send, door, latency) for entry in entries])


def check_at_once(at_once: int) -> str:
    """Promise: "" when `at_once` can work, otherwise one sentence. 0 windows would let nobody in: the send would hang forever."""
    if at_once < 1:
        return "--at-once must be at least 1, not " + str(at_once) + "."
    return ""
