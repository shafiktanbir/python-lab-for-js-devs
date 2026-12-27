"""Practice Kata 03 — Asyncio Patterns for JS Engineers.

Run `make practice-03` (or `python 03_concurrency_and_async/practice_03.py`).
Each exercise is checked independently — turn every [TODO] into [PASS]!
"""

from __future__ import annotations

import asyncio
import sys
from collections.abc import Awaitable, Callable


async def with_timeout[T](coro: Awaitable[T], timeout_s: float, fallback: T) -> T:
    """Await `coro` with a timeout; return `fallback` if it exceeds `timeout_s`."""
    raise NotImplementedError("TODO: Use asyncio.wait_for and catch TimeoutError")


async def map_concurrent(
    items: list[int],
    worker: Callable[[int], Awaitable[int]],
    max_concurrent: int = 3,
) -> list[int]:
    """Run async `worker` over `items` preserving input order, with at most `max_concurrent` in flight."""
    raise NotImplementedError("TODO: Use asyncio.Semaphore + asyncio.gather")


async def _check_with_timeout() -> None:
    async def slow() -> str:
        await asyncio.sleep(0.2)
        return "late"

    coro = slow()
    try:
        assert await with_timeout(coro, 0.02, "timed_out") == "timed_out"
    except NotImplementedError:
        coro.close()
        raise


async def _check_map_concurrent() -> None:
    active = 0
    peak = 0

    async def reverse_delay_double(n: int) -> int:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        # Earlier items finish LATER — tests that output preserves INPUT order!
        await asyncio.sleep((7 - n) * 0.005)
        active -= 1
        return n * 2

    res = await map_concurrent([1, 2, 3, 4, 5, 6], reverse_delay_double, max_concurrent=2)
    assert res == [2, 4, 6, 8, 10, 12], f"Order mismatch: {res}"
    assert peak <= 2, f"Expected concurrency <= 2, got {peak}"


async def _run_checks() -> None:
    checks = [
        ("with_timeout", _check_with_timeout),
        ("map_concurrent", _check_map_concurrent),
    ]
    passed = 0
    for name, fn in checks:
        try:
            await fn()
            print(f"  [PASS] {name}")
            passed += 1
        except NotImplementedError as err:
            print(f"  [TODO] {name} — {err}")
        except AssertionError as err:
            print(f"  [FAIL] {name} — {err}")
    print(f"\nScore: {passed}/{len(checks)} solved")
    sys.exit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    asyncio.run(_run_checks())
