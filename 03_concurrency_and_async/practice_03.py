"""Practice Kata 03 — Asyncio Patterns for JS Engineers.

Run `make practice-03` (or `python 03_concurrency_and_async/practice_03.py`).
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable


async def with_timeout[T](coro: Awaitable[T], timeout_s: float, fallback: T) -> T:
    """Await `coro` with a timeout; return `fallback` if it exceeds `timeout_s`."""
    raise NotImplementedError("TODO: Use asyncio.wait_for and catch TimeoutError")


async def map_concurrent(
    items: list[int],
    worker: Callable[[int], Awaitable[int]],
    max_concurrent: int = 3,
) -> list[int]:
    """Run async `worker` over `items` preserving order, with at most `max_concurrent` in flight."""
    raise NotImplementedError("TODO: Use asyncio.Semaphore + asyncio.gather")


async def _run_checks() -> None:
    async def slow() -> str:
        await asyncio.sleep(0.2)
        return "late"

    assert await with_timeout(slow(), 0.02, "timed_out") == "timed_out"

    active = 0
    peak = 0

    async def double_async(n: int) -> int:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        active -= 1
        return n * 2

    res = await map_concurrent([1, 2, 3, 4, 5, 6], double_async, max_concurrent=2)
    assert res == [2, 4, 6, 8, 10, 12]
    assert peak <= 2, f"Expected concurrency <= 2, got {peak}"
    print("PASS: Practice 03 all katas solved!")


if __name__ == "__main__":
    asyncio.run(_run_checks())
