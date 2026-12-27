from __future__ import annotations

from conftest import load_lab_module


def test_io_threads_faster_than_sequential() -> None:
    mod = load_lab_module("03_concurrency_and_async/01_gil_threads_vs_processes.py")
    seq_s, thr_s = mod.benchmark_io(num_tasks=6, sleep_s=0.03)
    assert thr_s < seq_s


async def test_asyncio_taskgroup_and_semaphore() -> None:
    mod = load_lab_module("03_concurrency_and_async/02_asyncio_vs_nodejs.py")
    res = await mod.structured_fetch([1, 2, 3])
    assert [r["value"] for r in res] == [10, 20, 30]
    limited = await mod.fetch_with_concurrency_limit([1, 2, 3, 4], max_concurrent=2)
    assert len(limited) == 4


def test_mini_event_loop_runs_concurrently() -> None:
    mod = load_lab_module("03_concurrency_and_async/03_mini_event_loop.py")
    loop = mod.MiniEventLoop()
    loop.create_task(mod.worker("a", steps=2, delay_s=0.01))
    loop.create_task(mod.worker("b", steps=2, delay_s=0.02))
    results = loop.run_until_complete()
    assert results == ["a:done(2)", "b:done(2)"]
