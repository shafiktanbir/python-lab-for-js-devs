"""Asyncio patterns compared directly to Node.js Promises & Event Loop."""

from __future__ import annotations

import asyncio
import time


async def fetch_item(item_id: int, delay_s: float = 0.03) -> dict[str, int]:
    """Async coroutine — calling fetch_item(1) does NOT start execution until awaited/scheduled!"""
    await asyncio.sleep(delay_s)
    return {"id": item_id, "value": item_id * 10}


async def fetch_with_concurrency_limit(item_ids: list[int], max_concurrent: int = 3) -> list[dict[str, int]]:
    """Bounded concurrency using asyncio.Semaphore (like JS `p-limit`)."""
    sem = asyncio.Semaphore(max_concurrent)

    async def guarded(item_id: int) -> dict[str, int]:
        async with sem:
            return await fetch_item(item_id, delay_s=0.02)

    return await asyncio.gather(*(guarded(i) for i in item_ids))


async def structured_fetch(item_ids: list[int]) -> list[dict[str, int]]:
    """Python 3.11+ TaskGroup — safer than Promise.all (cancels siblings on error)."""
    tasks: list[asyncio.Task[dict[str, int]]] = []
    async with asyncio.TaskGroup() as tg:
        for item_id in item_ids:
            tasks.append(tg.create_task(fetch_item(item_id, delay_s=0.02)))
    return [t.result() for t in tasks]


def blocking_disk_read(label: str) -> str:
    time.sleep(0.02)
    return f"loaded:{label}"


async def run_demo() -> None:
    print("=== 1. Coroutines Are Lazy (unlike JS eager Promises) ===")
    coro = fetch_item(1, delay_s=0.01)
    print(f"  Created coroutine object (hasn't run yet!): {coro}")
    result = await coro
    print(f"  Awaited result: {result}")

    print("\n=== 2. TaskGroup Structured Concurrency ===")
    t0 = time.perf_counter()
    results = await structured_fetch([1, 2, 3, 4, 5])
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"  Fetched {len(results)} items concurrently in {elapsed_ms:.1f} ms")

    print("\n=== 3. Semaphore Rate-Limiting (max_concurrent=2 for 6 items) ===")
    t0 = time.perf_counter()
    limited = await fetch_with_concurrency_limit([1, 2, 3, 4, 5, 6], max_concurrent=2)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"  Fetched {len(limited)} items with limit=2 in {elapsed_ms:.1f} ms")

    print("\n=== 4. Offloading Blocking Sync Code (`asyncio.to_thread`) ===")
    data = await asyncio.to_thread(blocking_disk_read, "config.json")
    print(f"  Offloaded result without freezing event loop: {data}")


if __name__ == "__main__":
    asyncio.run(run_demo())
