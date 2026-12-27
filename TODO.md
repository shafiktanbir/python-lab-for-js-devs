# Python Transition Playbook (`TODO.md`)

Open this file in your IDE and check off each box in order (`- [ ]` -> `- [x]`).
Zero guessing: every step tells you **what to read/edit**, **why it matters for a JS/TS engineer**, and **the exact command to run**.

---

## Day 1 — Runtime Mental Model, Core Gotchas & CPython Internals (~2 hrs)

- [ ] **Step 1: Verify your local environment (1 min)**
  - **Why:** Confirms `.venv`, `ruff`, `mypy`, `pytest`, and Django DB are ready before you touch code.
  - **Run:**
    ```bash
    make lint && make test
    ```
- [ ] **Step 2: Read Sections 1–5 of `docs/PYTHON_INTERNALS_FOR_JS_DEVS.md` (15 min)**
  - **Why:** Maps V8 JIT, Hidden Classes, tracing GC, prototypes, and block scope directly onto CPython bytecode, `PyObject`, refcounting, Descriptors, and LEGB.
  - **Open:** `docs/PYTHON_INTERNALS_FOR_JS_DEVS.md`
- [ ] **Step 3: Run & skim Module 01 demos (10 min)**
  - **Why:** Internalizes the 6 traps that break JS devs immediately (`[]`/`{}` falsiness, `is` vs `==`, mutable default args, late-binding closures, EAFP).
  - **Run:**
    ```bash
    .venv/bin/python 01_core_for_js_devs/01_types_mutability_gotchas.py
    .venv/bin/python 01_core_for_js_devs/02_collections_comprehensions.py
    .venv/bin/python 01_core_for_js_devs/03_functions_closures_eafp.py
    ```
- [ ] **Step 4: Solve Kata 01 (`01_core_for_js_devs/practice_01.py`) until `Score: 3/3 solved` (20 min)**
  - **What to implement:** `normalize_tags`, `safe_get` (handles falsy leaves `0`/`False`), and `memoize` (caches `None`).
  - **Check:**
    ```bash
    make practice-01
    ```
- [ ] **Step 5: Run & skim Module 02 CPython Internals demos (15 min)**
  - **Why:** Watch live bytecode (`dis.dis`), `tracemalloc` `__slots__` memory savings, a custom Data Descriptor (how `@property` & Django ORM fields work), `typing.Protocol` (TS interfaces), and C3 MRO.
  - **Run:**
    ```bash
    .venv/bin/python 02_oop_and_python_internals/01_bytecode_and_memory.py
    .venv/bin/python 02_oop_and_python_internals/02_data_model_and_descriptors.py
    .venv/bin/python 02_oop_and_python_internals/03_oop_mro_dataclasses.py
    ```
- [ ] **Step 6: Solve Kata 02 (`02_oop_and_python_internals/practice_02.py`) until `Score: 3/3 solved` (25 min)**
  - **What to implement:** `NonEmptyString` descriptor (per-instance storage + class access), `temporary_override` context manager (`try/finally` cleanup), and `running_average` lazy generator.
  - **Check:**
    ```bash
    make practice-02
    ```

---

## Day 2 — Concurrency, the GIL, `asyncio` vs Node.js & Applied Projects (~2 hrs)

- [ ] **Step 7: Read Section 6 of `docs/PYTHON_INTERNALS_FOR_JS_DEVS.md` (10 min)**
  - **Why:** Understand when the GIL is released (I/O syscalls) vs held (CPU loops), why Python coroutines are **lazy** (unlike eager JS Promises), and why `create_task()` needs a strong reference.
- [ ] **Step 8: Run the GIL benchmark, `asyncio` patterns, and the 60-line Event Loop (15 min)**
  - **Why:** Proves `ThreadPoolExecutor` (I/O) vs `ProcessPoolExecutor` (CPU) with real timings, and shows how an event loop schedules `yield` + `heapq` timers under the hood.
  - **Run:**
    ```bash
    .venv/bin/python 03_concurrency_and_async/01_gil_threads_vs_processes.py
    .venv/bin/python 03_concurrency_and_async/02_asyncio_vs_nodejs.py
    .venv/bin/python 03_concurrency_and_async/03_mini_event_loop.py
    ```
- [ ] **Step 9: Solve Kata 03 (`03_concurrency_and_async/practice_03.py`) until `Score: 2/2 solved` (25 min)**
  - **What to implement:** `with_timeout` (`asyncio.wait_for` + `TimeoutError`) and `map_concurrent` (`asyncio.Semaphore` + `asyncio.gather` preserving input order).
  - **Check:**
    ```bash
    make practice-03
    ```
- [ ] **Step 10: Run Module 04 Applied Projects (10 min)**
  - **Why:** Covers the video's Automation & ML projects with clean stdlib Python (`pathlib`, `csv`, `@dataclass`, `train_test_split`, `KNNClassifier`).
  - **Run:**
    ```bash
    .venv/bin/python 04_applied_projects/automation_pipeline.py
    .venv/bin/python 04_applied_projects/ml_fundamentals.py
    ```

---

## Day 3 — Django Under the Hood & Production ORM Discipline (~2 hrs)

- [ ] **Step 11: Read Section 7 of `docs/PYTHON_INTERNALS_FOR_JS_DEVS.md` & `05_django_under_the_hood/README.md` (10 min)**
  - **Why:** Maps Express/NestJS/Prisma onto Django WSGI/ASGI, middleware onion, lazy `QuerySet` ASTs, `select_related`, `prefetch_related`, and `transaction.atomic()`.
- [ ] **Step 12: Trace a real Django request across 4 files (15 min)**
  - **Open in order:**
    1. `05_django_under_the_hood/pyshop/middleware.py` (`X-Process-Time-Ms` header)
    2. `05_django_under_the_hood/products/urls.py`
    3. `05_django_under_the_hood/products/views.py` (compare `api_list_products` vs `api_list_products_naive`)
    4. `05_django_under_the_hood/products/tests.py` (`assertNumQueries(1)` vs `assertNumQueries(4)`)
- [ ] **Step 13: Boot Django & inspect the live API + middleware header (5 min)**
  - **Run:**
    ```bash
    make django-run
    # In another terminal:
    curl -i http://127.0.0.1:8000/products/api/
    ```
- [ ] **Step 14: Solve Kata 04 (`05_django_under_the_hood/products/practice_04.py`) until `OK` (30 min)**
  - **What to implement:** `list_categories_with_product_names` (`prefetch_related` in 2 SQL queries) and `decrement_stock_atomically` (`transaction.atomic()` + `select_for_update()` or atomic `F("stock")`).
  - **Check:**
    ```bash
    make practice-04
    ```

---

## Day 4 — Phase 2: Modern Async Production Backend (FastAPI + SQLAlchemy + Redis) (~2 hrs)

- [ ] **Step 15: Read `06_production_backend_simulation/README.md` & Section 8 Ecosystem Bridge (10 min)**
  - **Why:** Connects Zod -> Pydantic v2, Express/Hono -> FastAPI, Prisma -> Async SQLAlchemy 2.0, BullMQ -> Redis/ARQ worker.
- [ ] **Step 16: Boot FastAPI & test endpoints in interactive Swagger UI (15 min)**
  - **Run:**
    ```bash
    make fastapi-run
    # Open http://127.0.0.1:8001/docs and test POST /items -> GET /items -> POST /orders
    ```
- [ ] **Step 17: Solve Kata 05 (`06_production_backend_simulation/practice_05.py`) until `Score: 2/2 solved` (25 min)**
  - **What to implement:** `PaymentIntentRequest` Pydantic v2 currency validator + `IdempotentPaymentService.charge` (dedupe retries without enqueueing duplicate webhook events).
  - **Check:**
    ```bash
    make practice-05
    ```
- [ ] **Step 18: (Optional) Boot the full Postgres + Redis + FastAPI Docker stack (10 min)**
  - **Run:**
    ```bash
    docker compose -f 06_production_backend_simulation/docker-compose.yml up --build
    ```

---

## Final Graduation Gate (Run When All 5 Katas Are Solved)

```bash
make lint && make test && make practice-01 && make practice-02 && make practice-03 && make practice-04 && make practice-05
```

When every command above exits `0` with zero warnings, you have hands-on mastery across CPython internals, concurrency/asyncio, Django ORM, and FastAPI/SQLAlchemy/Redis production backends.
