# 03 — Concurrency, the GIL, and Async Under the Hood (vs Node.js)

JavaScript developers already understand event loops. Here is the exact mental model shift for Python.

## The Decision Matrix

| Workload | Best Tool in Python | Why? |
| :--- | :--- | :--- |
| **High-concurrency Network I/O** (HTTP clients, WebSockets, FastAPI, async DB) | `asyncio` | Single-threaded cooperative multitasking via OS `epoll`/`kqueue`. Scales to 10k+ concurrent connections with tiny memory footprint. |
| **Blocking/Sync I/O** (legacy sync DB drivers, `requests`, filesystem) | `concurrent.futures.ThreadPoolExecutor` (or `asyncio.to_thread`) | CPython **releases the GIL** during blocking I/O syscalls, so OS threads overlap I/O waits cleanly. |
| **CPU-bound Work** (image processing, crypto, parsing, heavy math) | `concurrent.futures.ProcessPoolExecutor` (`multiprocessing`) | The **GIL** allows only ONE thread to execute Python bytecode at a time per process. Multiple processes bypass the GIL across CPU cores. *(Note: Python 3.13+ introduced experimental free-threaded builds without the GIL.)* |

## Critical Differences: Python `asyncio` vs Node.js `libuv`

1. **Coroutines are LAZY; JS Promises are EAGER.**
   - In JS: `const p = fetch(url)` starts the network call immediately.
   - In Python: `coro = fetch(url)` does **nothing** until you `await coro` or schedule it with `asyncio.create_task(coro)`.
2. **Blocking the event loop:**
   - Calling `time.sleep(5)` inside `async def` freezes the entire event loop (just like a `while(true)` loop in Node). Use `await asyncio.sleep(5)` or `await asyncio.to_thread(blocking_fn)`.
3. **Structured Concurrency (`asyncio.TaskGroup`, Python 3.11+):**
   - Better than `Promise.all` — if one task raises an exception, `TaskGroup` automatically cancels all sibling tasks cleanly.

## Files
- `01_gil_threads_vs_processes.py` — Live benchmark: I/O-bound vs CPU-bound across threads & processes
- `02_asyncio_vs_nodejs.py` — `create_task`, `gather`, `TaskGroup`, `Semaphore` rate limiter, `to_thread`
- `03_mini_event_loop.py` — Build a working cooperative event loop from scratch in ~60 lines!
- `practice_03.py` — Hands-on async katas (`make practice-03`)

---
**Reading Sequence:** [← 02 OOP & Internals](../02_oop_and_python_internals/README.md) | [Index](../README.md) | [Next: 04 Applied Projects →](../04_applied_projects/README.md) *(60-min express: jump to [06 FastAPI Backend →](../06_production_backend_simulation/README.md))*
