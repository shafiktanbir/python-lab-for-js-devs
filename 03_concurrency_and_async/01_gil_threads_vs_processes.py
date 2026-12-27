"""GIL Demo: ThreadPoolExecutor shines on I/O-bound work; ProcessPoolExecutor shines on CPU-bound."""

from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def io_bound_task(duration_s: float) -> float:
    """Simulates a blocking network/DB call (releases the GIL during sleep/syscall)."""
    time.sleep(duration_s)
    return duration_s


def cpu_bound_task(n: int) -> int:
    """Pure Python CPU loop (holds the GIL continuously)."""
    total = 0
    for i in range(n):
        total += i * i
    return total


def benchmark_io(num_tasks: int = 8, sleep_s: float = 0.05) -> tuple[float, float]:
    t0 = time.perf_counter()
    for _ in range(num_tasks):
        io_bound_task(sleep_s)
    seq_s = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=num_tasks) as pool:
        list(pool.map(io_bound_task, [sleep_s] * num_tasks))
    threaded_s = time.perf_counter() - t0
    return seq_s, threaded_s


def benchmark_cpu(num_tasks: int = 4, work: int = 600_000) -> tuple[float, float]:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=num_tasks) as pool:
        list(pool.map(cpu_bound_task, [work] * num_tasks))
    threaded_s = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=num_tasks) as pool:
        list(pool.map(cpu_bound_task, [work] * num_tasks))
    multiprocess_s = time.perf_counter() - t0
    return threaded_s, multiprocess_s


def demo() -> None:
    print("=== 1. I/O-Bound Benchmark (8 x 50ms waits) ===")
    seq_s, thr_s = benchmark_io()
    print(f"  Sequential:         {seq_s * 1000:6.1f} ms")
    print(f"  ThreadPoolExecutor: {thr_s * 1000:6.1f} ms  (GIL released during I/O!)")

    print("\n=== 2. CPU-Bound Benchmark (4 pure-Python loops) ===")
    thr_cpu, proc_cpu = benchmark_cpu()
    print(f"  ThreadPoolExecutor:  {thr_cpu * 1000:6.1f} ms  (serialized by the GIL)")
    print(f"  ProcessPoolExecutor: {proc_cpu * 1000:6.1f} ms  (true multi-core parallelism)")


if __name__ == "__main__":
    demo()
