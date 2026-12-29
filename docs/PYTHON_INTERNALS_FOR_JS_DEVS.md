# Python Internals Deep Dive (For JavaScript / V8 / Node.js Engineers)

You already know how JavaScript works under the hood: **V8** (Ignition bytecode -> TurboFan JIT), **hidden classes (Shapes)**, **generational mark-and-sweep GC**, **prototype chains**, and **Node.js `libuv` (event loop, microtask vs macrotask queues, threadpool)**.

This guide maps every piece of **CPython 3.12+** (the standard Python runtime) and **Django** directly onto those mental models so you can reason about performance, memory, concurrency, and production bugs like a senior Python engineer.

---

## 1. Execution Pipeline: V8 (JIT) vs CPython (Bytecode VM)

### JavaScript (V8)
```
source.js -> Parser -> AST -> Ignition (Bytecode) -> Profiler -> TurboFan (Native Machine Code JIT)
```
V8 dynamically compiles hot functions into optimized native machine code using inline caches (ICs) and speculative type feedback.

### Python (CPython 3.12+)
```
source.py -> Tokenizer/PEG Parser -> AST -> Compiler -> Bytecode (.pyc in __pycache__) -> CPython VM (ceval.c)
```
1. **Compilation is automatic & cached:** Importing a module compiles `.py` to bytecode and caches it in `__pycache__/*.pyc`. Running a script compiles it in memory.
2. **Stack-based Virtual Machine:** CPython executes bytecode instructions (`LOAD_FAST`, `BINARY_OP`, `CALL`, `RETURN_VALUE`) inside a giant C dispatch loop (`_PyEval_EvalFrameDefault` in `Python/ceval.c`).
3. **Adaptive Specializing Interpreter (PEP 659, Python 3.11+):** CPython does *not* have a full native JIT like TurboFan (Python 3.13+ introduced an experimental copy-and-patch JIT). Instead, hot bytecode instructions specialize in-place (e.g., `BINARY_OP` -> `BINARY_OP_ADD_INT`) to skip generic type checks.
4. **Why Python is still fast in production:** Heavy compute libraries (`NumPy`, `PyTorch`, `Polars`, `cryptography`, `orjson`, `pydantic-core`) execute tight loops in **C or Rust** extensions, bypassing the Python bytecode loop entirely.

**Try it in your IDE:** Run [`02_oop_and_python_internals/01_bytecode_and_memory.py`](../02_oop_and_python_internals/01_bytecode_and_memory.py) to inspect real CPython bytecode with `dis.dis()`.

---

## 2. Everything Is a Heap-Allocated `PyObject` (No Primitive Unboxed Values)

In V8, small integers (`Smi`) are tagged pointers with zero heap allocation.
In CPython, **every value — even an integer, boolean, or function — is a `PyObject` C struct**:

```c
// Conceptual CPython object header (Include/object.h)
typedef struct _object {
    Py_ssize_t ob_refcnt;   // Reference count (immortal sentinel on 3.12+ PEP 683 singletons)
    PyTypeObject *ob_type;  // Pointer to the object's class/type
} PyObject;
```

### Key Runtime Consequences
- **Variables are name bindings (pointers), not boxes:** `a = [1, 2]; b = a` binds both names to the same `PyObject*`. Immutable objects (`int`, `float`, `str`, `tuple`) cannot be mutated in place, so `x += 1` creates/binds a new `int`.
- **Immortal Objects (PEP 683, Python 3.12+):** Singletons like `None`, `True`, `False`, and small ints `-5..256` are statically allocated **immortal objects** whose refcount is never incremented/decremented (eliminating cache-line bouncing across threads).
- **Identity (`is`) vs Value (`==`) & Constant Folding:** Inside the *same* code object, `a = 1000; b = 1000; a is b` can evaluate to `True` due to compiler constant folding, while `int("1000") is int("1000")` is `False`. **Always use `==` for value equality; use `is` only for singletons (`None`, `True`, `False`, `NotImplemented`, or custom sentinels like `_MISSING = object()`).**
- **Subtle `bool` trap:** `bool` is a subclass of `int` (`True == 1` and `hash(True) == hash(1)`), so `{1: "a", True: "b"}` collapses to `{1: "b"}`!
- **Instance Memory (`__dict__` vs `__slots__` vs V8 Hidden Classes):**
  - V8 uses **Hidden Classes (Shapes)** so objects with the same property layout share one descriptor table and store values in a compact flat array.
  - Python 3.11+ stores instance attributes inline in a key-sharing values array and only materializes a full `__dict__` lazily if accessed; adding `__slots__ = ("x", "y")` removes `__dict__` and `__weakref__` overhead completely, cutting real heap footprint by **~30–60%** (measured via `tracemalloc` over 5,000 instances in our lab).

---

## 3. Memory Management: Refcounting + Cyclic GC + `pymalloc`

| Aspect | V8 (Node.js) | CPython 3.12+ |
| :--- | :--- | :--- |
| **Primary deallocation** | Tracing GC (Scavenger / Mark-Sweep-Compact) | **Reference Counting (`ob_refcnt`)** — immediate when refcount hits `0` |
| **Cycle handling** | Handled natively by tracing GC | **Generational Cyclic GC (`gc` module)** — 3 generations (`0`, `1`, `2`) tracking mutable containers (atomic-only tuples like `(1, "a")` are untracked) |
| **Allocator** | V8 Heap (New Space / Old Space) | **`pymalloc`** — 256KB **arenas** -> 4KB **pools** -> fixed-size **blocks** for small objects (`<= 512` bytes) |
| **Resource cleanup** | `try/finally` or `using` | Context Managers (`with open(...) as f:`) call `__enter__` / `__exit__` deterministically |

**Frame Exit vs Block Exit:** Local variables are freed when their **function frame exits** (or on `del` / rebind) — *not* at the end of an `if` or `for` block, because `if`/`for`/`with` do not create scopes in Python. (Exception: `except Exception as e:` explicitly unbinds `e` at the end of the `except` block to break traceback reference cycles.)

---

## 4. Object Model, Attribute Lookup, Descriptors & MRO

### JavaScript Prototype Chain vs Python Descriptor Protocol
In JS, `obj.prop` walks `obj -> obj.__proto__ -> ... -> Object.prototype`.
In Python, `obj.attr` follows a strict priority order (`object.__getattribute__`):

1. **Data Descriptors** on `type(obj)` (in MRO order) — objects defining `__get__` AND (`__set__` or `__delete__`), such as `@property` or Django ORM fields.
2. **Instance namespace** (`obj.__dict__["attr"]`).
3. **Non-Data Descriptors & Class attributes** on `type(obj)` — objects defining only `__get__` (this is how regular **methods** work: a Python function is a non-data descriptor whose `__get__` binds `self` into a bound method!).
4. **`__getattr__(self, name)`** fallback if defined.
5. Raises `AttributeError`.

### Why Descriptors Matter
- `@property` is a built-in Data Descriptor.
- **Django ORM fields** (`models.CharField`, `models.ForeignKey`) are Descriptors — accessing `product.category` invokes `ForwardManyToOneDescriptor.__get__()`, returning either the pre-joined `Category` (from `select_related`) or firing a lazy SQL `SELECT`!

### C3 Linearization (MRO)
Python supports multiple inheritance (mixins) via **C3 Linearization** (`ClassName.__mro__`). `super()` does **not** mean "call my parent class" — it means "call the **next class in `type(self).__mro__`**."

---

## 5. Scopes & Closures: LEGB vs JS Lexical Block Scope

Python resolves variable names using **LEGB**: **L**ocal -> **E**nclosing (`nonlocal`) -> **G**lobal (`global`) -> **B**uilt-in.

- `if`, `for`, `while`, and `with` do **not** create a new scope (only `def`, `class`, `lambda`, and generator expressions create frames; since **PEP 709** in Python 3.12, list/dict/set comprehensions are inlined into the enclosing frame while preserving isolated loop variables).
- Closures capture variables by **cell reference (late binding)**, just like `var` in JS loops.

---

## 6. Concurrency, the GIL, and `asyncio` Under the Hood (vs Node.js `libuv`)

### The GIL (Global Interpreter Lock)
CPython uses a process-wide mutex — the **GIL** — so only **one OS thread executes Python bytecode at a time**:
- **I/O-bound work:** Blocking OS syscalls and C-extension drivers that wrap calls in `Py_BEGIN_ALLOW_THREADS` (`socket`, `time.sleep`, `psycopg` C/libpq, `sqlite3`) **release the GIL** so other threads run concurrently. (Pure-Python drivers do *not* release the GIL during Python parsing.)
- **CPU-bound work:** Pure Python loops hold the GIL (switching every ~5ms via `sys.getswitchinterval()`). Use `ProcessPoolExecutor` for true multi-core parallelism (note: workers require `pickle`-able functions/args and an `if __name__ == "__main__":` guard on `spawn` platforms).
- **Python 3.13+ Note:** Experimental free-threaded builds (PEP 703, `--disable-gil`) remove the GIL using biased & deferred refcounting.

### How `asyncio` Works Under the Hood (vs Node.js `libuv`)

```
+-------------------------------------------------------------------+
|                     Single-Threaded Event Loop                    |
|                                                                   |
|  [ Ready Queue (FIFO deque) ] <--- [ Min-Heap Timers (heapq) ]    |
|            |                                ^                     |
|            v                                |                     |
|     Step Task/Coro  --->  OS Selector (epoll / kqueue / IOCP)     |
|     until `await`         waits for non-blocking sockets          |
+-------------------------------------------------------------------+
```

| Concept | Node.js (`libuv`) | Python (`asyncio`) |
| :--- | :--- | :--- |
| Event Loop | Always running (`libuv` in C) | Explicit `asyncio.run()` (`SelectorEventLoop` via `epoll`/`kqueue`) |
| Microtask vs Ready Queue | Separate **microtask queue** (Promise `.then` drains completely before next macrotask — can starve I/O) | **Single FIFO ready queue** (`loop.call_soon`); no separate microtask starvation queue |
| Async Unit | `Promise` (**eager** — starts immediately on construction) | Coroutine (**lazy** — nothing runs until `await` or `asyncio.create_task()`) |
| Blocking Work Offload | `libuv` 4-thread pool (`UV_THREADPOOL_SIZE`) | `await asyncio.to_thread(fn)` (runs in `ThreadPoolExecutor` — **still shares the GIL**, so use only for blocking I/O, not CPU!) |
| Error Aggregation | `Promise.all` (first rejection) / `Promise.allSettled` | `asyncio.TaskGroup` cancels siblings and raises **`ExceptionGroup`** (`except*`); `asyncio.gather(..., return_exceptions=True)` mirrors `Promise.allSettled` |
| **Fire-and-Forget Footgun** | Unawaited Promises stay alive until settled | `asyncio.create_task()` holds only a **weak reference** — save the task in a `set` or GC can destroy it mid-flight! |

**Try it in your IDE:** Read and run [`03_concurrency_and_async/03_mini_event_loop.py`](../03_concurrency_and_async/03_mini_event_loop.py).

---

## 7. How Django Works Under the Hood (vs Express / NestJS)

### Request/Response Lifecycle
```
HTTP Request
  -> Gunicorn (WSGI) / Uvicorn (ASGI)
    -> WSGIHandler (pyshop/wsgi.py) / ASGIHandler (pyshop/asgi.py)
      -> Middleware __call__ (INBOUND — outer to inner)
        -> URLResolver (pyshop/urls.py -> products/urls.py)
          -> View function / Class-Based View
            -> Django ORM QuerySet (lazy SQL AST -> DB driver)
          <- HttpResponse / JsonResponse
      <- Middleware __call__ (OUTBOUND — inner to outer, e.g. X-Process-Time-Ms)
  <- HTTP Response
```

### Production Django Nuances Every JS/Node Engineer Hits
1. **Metaclass (`ModelBase`) & Lazy `QuerySet`:** Chaining `.filter().order_by()` only clones an internal SQL AST (`sql.Query`). **Zero SQL executes** until you iterate, slice, or call `list()`.
2. **N+1 Query Elimination:**
   - `select_related("fk")` -> Single SQL `INNER/LEFT JOIN` (for `ForeignKey` / `OneToOne`).
   - `prefetch_related("reverse_fk_or_m2m")` -> 2 SQL queries (`WHERE child.parent_id IN (...)` or through-table lookup) joined in Python memory.
3. **Async Views & `SynchronousOnlyOperation`:** Calling sync ORM methods (including lazy `product.category` descriptor access!) inside an `async def` view raises `SynchronousOnlyOperation`. Use Django's async ORM methods (`aget`, `afilter`, `async for`) or `sync_to_async`, and make custom middleware async-capable if running under ASGI to avoid thread-hopping overhead.
4. **DB Connections & Concurrency:** Unlike Node ORMs with built-in pools, Django closes DB connections per request by default unless you configure `CONN_MAX_AGE` (or Django 5.1+ native connection pooling). For race-safe updates (like inventory/balance decrements), wrap in `with transaction.atomic():` and use `select_for_update()` or atomic `F("stock") - qty` SQL expressions.

---

## 8. JS/TS -> Modern Python Ecosystem Bridge

| JS / TS Stack | Modern Python Equivalent |
| :--- | :--- |
| `npm` / `pnpm` + `package.json` | `uv` + `pyproject.toml` + `uv.lock` |
| `tsc` (TypeScript compiler) | `pyright` / `mypy` (static type checkers) |
| `ESLint` + `Prettier` | `ruff` (linter + formatter in Rust) |
| `Zod` | `Pydantic v2` (Rust-backed validation) |
| `Express` / `Hono` / `NestJS` | `FastAPI` (async APIs) / `Django` (batteries-included) |
| `Prisma` / `Drizzle` / `TypeORM` | `Django ORM` / `SQLAlchemy 2.0` |
| `Vitest` / `Jest` | `pytest` + `pytest-asyncio` |
| `BullMQ` | `Celery` / `ARQ` / `Dramatiq` |

---

## 9. Imports, Packages & Virtualenvs (vs ESM & `node_modules`)

The #1 day-one friction point for JS/TS engineers in Python is `ModuleNotFoundError` and how Python resolves imports:

| Concept | Node.js / TypeScript | Python 3.12+ |
| :--- | :--- | :--- |
| Dependency isolation | Local `./node_modules` folder per repo | Isolated **`.venv/`** virtualenv per repo (`uv venv` + `uv pip install -e ".[dev]"`) |
| Manifest & lockfile | `package.json` + `pnpm-lock.yaml` | `pyproject.toml` + `uv.lock` |
| Module search path | Walks up parent `node_modules/` directories | Searches **`sys.path`** in order: script dir (or CWD for `python -m`), `PYTHONPATH`, stdlib, `.venv/.../site-packages` |
| Package marker | Any folder with `index.ts` or `package.json` | A directory with `__init__.py` (regular package) — without it, tools/pytest treat it as a namespace package |
| Running internal modules | `node src/server.js` | **`python -m pkg.module`** (runs inside package context so relative imports like `from .database import Item` work!) |
| Editable local install | Workspace link (`workspace:*`) | `uv pip install -e .` (puts your project root on `sys.path` cleanly — no `sys.path.append("../..")` hacks) |

### 3 Rules That Eliminate 99% of Python Import Bugs
1. **Always activate/use `.venv/bin/python` (never system `python3`):** If `pytest` or `uvicorn` says a package is missing, you invoked the wrong interpreter.
2. **Never run a submodule file directly with `python pkg/sub.py` if it uses relative imports (`from .foo import bar`):** Run `python -m pkg.sub` from the parent directory instead.
3. **Avoid naming your script after a stdlib or third-party package** (e.g., `redis.py`, `json.py`, `http.py`) — because CWD is first on `sys.path`, your file will shadow the real library!

---
**Reading Sequence:** [← Index (60-Min Path)](../README.md) | [Next: 01 Core Python Gotchas →](../01_core_for_js_devs/README.md) | [Full Checklist (`TODO.md`)](../TODO.md)
