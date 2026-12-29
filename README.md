# Python Lab for JS/TS Engineers

A fast-track, hands-on **Python, CPython internals, concurrency, and Django** practice repository built for engineers with JavaScript/TypeScript backgrounds.

Instead of sitting through 6+ hours of beginner syntax tutorials (specifically distilled from Programming with Mosh's [Python Full Course for Beginners](https://www.youtube.com/watch?v=_uQrJ0TkZlc)), this repo compresses every concept from that curriculum into runnable scripts and katas—then goes deep into what production backend engineers actually need: **CPython bytecode & memory**, **descriptors & data model**, **the GIL vs `threading` vs `multiprocessing` vs `asyncio` (compared to Node.js)**, and **how Django works under the hood (WSGI, middleware onion, ORM lazy queries, N+1 prevention)**.

> **Start Here — Choose Your Track:**
> - **Track A — 60-Minute Senior Express Read:** Follow the 5-step numbered reading sequence below to absorb CPython internals, concurrency, Django, and FastAPI in 1 hour.
> - **Track B — Full 4-Day Hands-On Lab (~6–8 hrs):** Open [**`TODO.md`**](./TODO.md) for 18 ordered checkboxes + 5 graded practice katas + Docker Postgres/Redis stack.

---

## Start Here: 60-Minute Reading Sequence (Zero Guessing)

Read and run these files **in exact order** if you are a senior JS/TS engineer who wants the full Python backend mental model in 1 hour:

1. **0–15 min — Runtime & Internals Map:** Read [**`docs/PYTHON_INTERNALS_FOR_JS_DEVS.md`**](./docs/PYTHON_INTERNALS_FOR_JS_DEVS.md) *(V8/libuv/ESM → CPython/GIL/asyncio/imports)*.
2. **15–25 min — Core JS→Python Traps:** Read & run [`01_core_for_js_devs/README.md`](./01_core_for_js_devs/README.md) → [`01_types_mutability_gotchas.py`](./01_core_for_js_devs/01_types_mutability_gotchas.py) → [`03_functions_closures_eafp.py`](./01_core_for_js_devs/03_functions_closures_eafp.py).
3. **25–40 min — GIL & `asyncio` vs Node.js:** Read & run [`03_concurrency_and_async/README.md`](./03_concurrency_and_async/README.md) → [`01_gil_threads_vs_processes.py`](./03_concurrency_and_async/01_gil_threads_vs_processes.py) → [`02_asyncio_vs_nodejs.py`](./03_concurrency_and_async/02_asyncio_vs_nodejs.py) → [`03_mini_event_loop.py`](./03_concurrency_and_async/03_mini_event_loop.py).
4. **40–50 min — Modern Async Backend (FastAPI + SQLAlchemy 2.0):** Read [`06_production_backend_simulation/README.md`](./06_production_backend_simulation/README.md) → [`sim_api/app.py`](./06_production_backend_simulation/sim_api/app.py) → [`sim_api/database.py`](./06_production_backend_simulation/sim_api/database.py).
5. **50–60 min — Django Request Lifecycle & N+1 Proof:** Read [`05_django_under_the_hood/README.md`](./05_django_under_the_hood/README.md) → [`pyshop/middleware.py`](./05_django_under_the_hood/pyshop/middleware.py) → [`products/views.py`](./05_django_under_the_hood/products/views.py), then run `make test`.

*(Every guide and module README ends with a `← Prev | Next →` link so you never lose your place.)*

---

## Quickstart

Requires **Python 3.12+** and [`uv`](https://docs.astral.sh/uv/) (or standard `venv` + `pip`). Pre-configured `.vscode/settings.json` and `.vscode/launch.json` are included for instant IDE debugging and pytest discovery.

```bash
# 1. Create venv, install deps (Django, pytest, ruff, mypy), and run Django migrations
make setup

# 2. Run the full verification suite (pytest + Django ORM/N+1 tests) + lint/typecheck
make lint
make test

# 3. Run all interactive concept demos & benchmarks
make demos

# 4. Solve hands-on practice katas (each prints a per-exercise [PASS]/[TODO] scorecard!)
make practice-01    # Core Python, safe_get, memoize
make practice-02    # Descriptors, context manager, generator
make practice-03    # Asyncio timeout + bounded concurrency preserving order
make practice-04    # Django ORM prefetch_related (2 queries) + atomic stock decrement
make practice-05    # FastAPI/Pydantic v2 validator + Idempotent payment + async queue

# 5. Boot the Django or FastAPI lab servers
make django-run     # Django on http://127.0.0.1:8000/products/api/
make fastapi-run    # FastAPI on http://127.0.0.1:8001/docs
```

---

## Curriculum Map (6h Video -> Fast-Track Lab)

| Video Section (Mosh) | Lab Module | What You Practice & Learn |
| :--- | :--- | :--- |
| `00:00` – `02:30` Variables, Types, Strings, Control Flow, Lists, Tuples, Unpacking, Dicts | [`01_core_for_js_devs/`](./01_core_for_js_devs/) | JS vs Python mental model, truthiness traps (`[]` is falsy!), `is` vs `==`, mutable default arg bug, slicing, comprehensions vs `.map/.filter` |
| `02:30` – `03:01` Functions, `*args/**kwargs`, Exceptions | [`01_core_for_js_devs/`](./01_core_for_js_devs/) | LEGB scope & closures, decorators, EAFP (`try/except`) vs LBYL, custom exceptions |
| `03:01` – `03:55` Classes, Inheritance, Modules, Packages, `pathlib`, `pip` | [`02_oop_and_python_internals/`](./02_oop_and_python_internals/) | CPython execution (`AST -> Bytecode -> PVM` via `dis`), refcounting + GC, `__slots__`, dunder protocols, **Descriptors** (how `@property` & ORM fields work), `dataclass`, `Protocol` (TS interfaces), C3 MRO |
| *(Senior Deep Dive — Beyond Video)* | [`03_concurrency_and_async/`](./03_concurrency_and_async/) | The **GIL**, `threading` vs `ProcessPoolExecutor` benchmarks, `asyncio` vs Node.js `libuv` (lazy coroutines vs eager Promises!), `TaskGroup`, `Semaphore`, and a **60-line Event Loop from scratch** |
| `03:55` – `04:58` Project 1 (Automation) & Project 2 (Machine Learning) | [`04_applied_projects/`](./04_applied_projects/) | Zero-bloat CSV/report batch pipeline (`pathlib` + `csv` + `dataclasses`) and a pure-Python train/test split + k-NN classifier so you see how ML works under the hood |
| `04:58` – `06:14` Project 3 (Django Website) + Internals | [`05_django_under_the_hood/`](./05_django_under_the_hood/) | Full runnable Django 5 app (`pyshop`), WSGI vs ASGI, custom timing middleware (Express comparison), ORM lazy `QuerySet`, and `assertNumQueries` proving `select_related` kills N+1 queries |
| *(Phase 2 — Production Async Backend)* | [`06_production_backend_simulation/`](./06_production_backend_simulation/) | **FastAPI + Pydantic v2 + Async SQLAlchemy 2.0 + Redis/InMemory Worker Queue + Docker Compose (Postgres/Redis)** with async ASGI integration tests (`httpx`) & idempotency kata |

---

## High-Signal JS/TS -> Python Cheat Sheet

| Concept | JavaScript / TypeScript | Python 3.12+ |
| :--- | :--- | :--- |
| Empty array/object truthiness | `Boolean([]) === true`, `Boolean({}) === true` | `bool([]) is False`, `bool({}) is False` |
| Equality vs Identity | `===` (value for primitives, ref for objects) | `==` (value via `__eq__`), `is` (memory identity) |
| Null / Undefined | `null` and `undefined` | Only `None` (singleton; always check `x is None`) |
| Block scoping | `let` / `const` are block-scoped | `if`/`for`/`with` do **not** create a new scope — only functions, classes, comprehensions do |
| Default args | Evaluated on **every call** | Evaluated **once at function definition time** (never use `def f(x=[])`) |
| Array `.map().filter()` | `arr.filter(x => x > 0).map(x => x * 2)` | `[x * 2 for x in arr if x > 0]` (or generator `(x * 2 for ...)` for lazy eval) |
| Interfaces / Structural typing | `interface User { id: number }` | `typing.Protocol` (duck typing + static checkable) |
| Async invocation | `fetchData()` **starts immediately** (eager Promise) | `fetch_data()` returns a **lazy coroutine** — nothing runs until `await` or `create_task()` |
| Concurrency model | Single-threaded event loop (`libuv`) + Worker Threads | Single-threaded `asyncio` + OS Threads (GIL-bound for CPU) + Multiprocessing (true CPU parallelism) |
| Package manager | `npm` / `pnpm` + `package.json` | `uv` (or `pip`) + `pyproject.toml` + `.venv` |

---

## Suggested 4-Day Fast-Track Study Plan (Full Hands-On Mastery)

Follow the step-by-step checklist in [**`TODO.md`**](./TODO.md):

- **Day 1 (~2 hrs):** Read `docs/PYTHON_INTERNALS_FOR_JS_DEVS.md` (Sections 1–5), run `01_core_for_js_devs/` & `02_oop_and_python_internals/` demos, and solve `practice_01.py` & `practice_02.py`.
- **Day 2 (~2 hrs):** Read Section 6, run the GIL benchmark and mini event loop in `03_concurrency_and_async/`, solve `practice_03.py`, and run `04_applied_projects/`.
- **Day 3 (~2 hrs):** Read Section 7, trace a Django request in `05_django_under_the_hood/` (`middleware.py -> urls.py -> views.py -> models.py`), run `make test-django`, and solve `practice_04.py`.
- **Day 4 (~2 hrs):** Read Sections 8–9 & `06_production_backend_simulation/README.md`, boot FastAPI (`make fastapi-run`), solve `practice_05.py` (Pydantic v2 + idempotent payments), and optionally run the Docker Postgres/Redis stack.
