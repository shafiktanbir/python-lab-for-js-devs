"""Under the Hood: A 60-line Cooperative Event Loop built from scratch with generators & heapq.

This demystifies how Python's `asyncio` (and conceptually JS's event loop) pauses tasks at
`yield`/`await`, tracks timers in a min-heap, and resumes tasks when ready.
"""

from __future__ import annotations

import heapq
import time
from collections import deque
from collections.abc import Generator
from dataclasses import dataclass, field


@dataclass(order=True)
class SleepTimer:
    wake_at: float
    seq: int
    task: Generator[float | None, None, str] = field(compare=False)


class MiniEventLoop:
    def __init__(self) -> None:
        self.ready: deque[Generator[float | None, None, str]] = deque()
        self.sleeping: list[SleepTimer] = []
        self.results: list[str] = []
        self._seq = 0

    def create_task(self, coro: Generator[float | None, None, str]) -> None:
        self.ready.append(coro)

    def run_until_complete(self) -> list[str]:
        while self.ready or self.sleeping:
            # 1. Move any expired timers into the ready queue
            now = time.monotonic()
            while self.sleeping and self.sleeping[0].wake_at <= now:
                timer = heapq.heappop(self.sleeping)
                self.ready.append(timer.task)

            # 2. If nothing is ready yet, sleep until the next timer expires
            if not self.ready:
                wait = max(0.0, self.sleeping[0].wake_at - time.monotonic())
                time.sleep(wait)
                continue

            # 3. Step the next ready coroutine forward until its next `yield`
            task = self.ready.popleft()
            try:
                delay = next(task)
                if delay is not None and delay > 0:
                    self._seq += 1
                    heapq.heappush(self.sleeping, SleepTimer(time.monotonic() + delay, self._seq, task))
                else:
                    self.ready.append(task)
            except StopIteration as done:
                self.results.append(str(done.value))
        return self.results


def worker(name: str, steps: int, delay_s: float) -> Generator[float | None, None, str]:
    for _step in range(1, steps + 1):
        yield delay_s  # Equivalent to `await asyncio.sleep(delay_s)`
    return f"{name}:done({steps})"


def demo() -> None:
    loop = MiniEventLoop()
    loop.create_task(worker("fast-job", steps=2, delay_s=0.01))
    loop.create_task(worker("slow-job", steps=2, delay_s=0.03))

    t0 = time.perf_counter()
    results = loop.run_until_complete()
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"MiniEventLoop completed in {elapsed_ms:.1f} ms -> {results}")


if __name__ == "__main__":
    demo()
