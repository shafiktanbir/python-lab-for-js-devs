# Python Internals Deep Dive (For JavaScript / V8 / Node.js Engineers)

You already know how JavaScript works under the hood: **V8** (Ignition bytecode -> TurboFan JIT), **hidden classes (Shapes)**, **generational mark-and-sweep GC**, **prototype chains**, and **Node.js `libuv` (event loop, microtask vs macrotask queues, threadpool)**.

This guide maps every piece of **CPython** (the standard Python runtime) and **Django** directly onto those mental models so you can reason about performance, memory, concurrency, and bugs like a senior Python engineer.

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
3. **Adaptive Specializing Interpreter (PEP 659, Python 3.11+):** CPython does *not* have a full native JIT like TurboFan (though Python 3.13+ introduced an experimental copy-and-patch JIT). Instead, hot bytecode instructions specialize in-place (e.g., `BINARY_OP` -> `BINARY_OP_ADD_INT`) to skip generic type checks.
4. **Why Python is still fast in production:** Heavy compute libraries (`NumPy`, `PyTorch`, `Polars`, `cryptography`, `orjson`, `pydantic-core`) execute tight loops in **C or Rust** extensions, bypassing the Python bytecode loop entirely.

**Try it in your IDE:** Run [`02_oop_and_python_internals/01_bytecode_and_memory.py`](../02_oop_and_python_internals/01_bytecode_and_memory.py) to inspect real CPython bytecode with `dis.dis()`.

---

## 2. Everything Is a Heap-Allocated `PyObject` (No Primitive Unboxed Values)

In V8, small integers (`Smi`) are tagged pointers with zero heap allocation.
In CPython, **every value — even the integer `1`, `True`, or a function — is a C struct on the heap**:

```c
// Simplified CPython C struct (Include/object.h)
typedef struct _object {
    Py_ssize_t ob_refcnt;   // Reference count (memory management)
    PyTypeObject *ob_type;  // Pointer to the object's class/type
} PyObject;
```

### Consequence #1: Variables Are Name Bindings (Pointers), Not Boxes
- `a = [1, 2]; b = a` binds both names to the **same** `PyObject*` on the heap (identical to JS objects).
- Integers, floats, strings, and tuples are **immutable** `PyObject`s, so `x = 1; x += 1` creates a new `int` object and rebinds `x`.
- **Small Int & String Interning:** CPython pre-allocates integers `-5` through `256` at startup as singletons (and interns identifier-like strings). That is why `a = 256; b = 256; a is b` is `True`, while `a = 1000; b = 1000; a is b` can be `False`. **Always use `==` for value equality, and `is` ONLY for singletons (`None`, `True`, `False`).**

### Consequence #2: Instance Memory (`__dict__` vs `__slots__` vs V8 Hidden Classes)
- V8 uses **Hidden Classes (Shapes)** so objects with the same property layout share one descriptor table and store values in a compact flat array.
- CPython by default gives **every object instance its own hash table (`__dict__`)** (partially mitigated by PEP 412 key-sharing dicts, still ~250–344 bytes per instance).
- Adding `__slots__ = ("x", "y")` eliminates `__dict__` and lays out fixed C pointers directly in the object struct (~48 bytes — a **~7x reduction** in our lab benchmark!).

---

## 3. Memory Management: Refcounting + Cyclic GC + `pymalloc`

| Aspect | V8 (Node.js) | CPython |
| :--- | :--- | :--- |
| **Primary deallocation** | Tracing GC (Scavenger / Mark-Sweep-Compact) | **Reference Counting (`ob_refcnt`)** — immediate, deterministic |
| **Cycle handling** | Handled natively by tracing GC | **Generational Cyclic GC (`gc` module)** — 3 generations (`0`, `1`, `2`) tracking only container objects (`list`, `dict`, `class` instances) |
| **Allocator** | V8 Heap (New Space / Old Space) | **`pymalloc`** — manages 256KB **arenas** -> 4KB **pools** -> fixed-size **blocks** for small objects (`<= 512` bytes) to avoid `malloc()` fragmentation |
| **Resource cleanup** | No deterministic destructor; `try/finally` or `using` | Context Managers (`with open(...) as f:`) call `__enter__` / `__exit__` deterministically |

### Why Refcounting Matters to You
When a local variable goes out of scope and `ob_refcnt` hits `0`, CPython frees it **on the exact line** — no waiting for a GC pause. Only reference cycles (`a.next = b; b.prev = a`) wait for the cyclic GC.

---

## 4. Object Model, Attribute Lookup, Descriptors & MRO

### JavaScript Prototype Chain vs Python Class + Descriptor Lookup
In JS, `obj.prop` walks `obj -> obj.__proto__ -> ... -> Object.prototype`.
In Python, `obj.attr` follows a strict **Data Model** priority order (`object.__getattribute__`):

1. **Data Descriptors** on `type(obj)` (or its base classes in MRO order) — objects defining `__get__` AND (`__set__` or `__delete__`), such as `@property` or Django ORM fields.
2. **Instance dictionary** (`obj.__dict__["attr"]`).
3. **Non-Data Descriptors & Class attributes** on `type(obj)` — objects defining only `__get__` (this is how regular **methods** work! A Python function is a non-data descriptor whose `__get__` binds `self` to produce a bound method!).
4. **`__getattr__(self, name)`** fallback if defined.
5. Raises `AttributeError`.

### Why Descriptors Are the Secret Sauce of Python
- `@property` is just a built-in Data Descriptor.
- Bound methods (`user.save()`) work because functions implement `__get__`!
- **Django ORM fields** (`models.CharField`, `models.ForeignKey`) are Descriptors — accessing `product.category` triggers `ForwardManyToOneDescriptor.__get__()`, which either returns the cached `Category` (if `select_related` was used) or fires a lazy SQL `SELECT`!

### C3 Linearization (MRO)
Python supports multiple inheritance (mixins). To resolve diamond inheritance deterministically without ambiguity, Python uses the **C3 Linearization algorithm** (`ClassName.__mro__`). `super()` does **not** mean "call my parent class" — it means "call the **next class in `type(self).__mro__`**."

**Try it in your IDE:** Run [`02_oop_and_python_internals/02_data_model_and_descriptors.py`](../02_oop_and_python_internals/02_data_model_and_descriptors.py) and [`03_oop_mro_dataclasses.py`](../02_oop_and_python_internals/03_oop_mro_dataclasses.py).

---

## 5. Scopes & Closures: LEGB vs JS Lexical Block Scope

Python resolves variable names using **LEGB**:
1. **L (Local):** Inside the current function.
2. **E (Enclosing):** Outer closure functions (mutate via `nonlocal x`).
3. **G (Global):** Module top-level (mutate via `global x`).
4. **B (Built-in):** `len`, `int`, `Exception`, etc.

**Key difference from JS `let`/`const`:** `if`, `for`, `while`, and `with` blocks do **not** create a new scope in Python — only `def`, `class`, `lambda`, and comprehensions do. And closures capture variables by **cell reference (late binding)**, just like `var` in JS loops.

---

## 6. Concurrency, the GIL, and `asyncio` Under the Hood (vs Node.js `libuv`)

### What Is the GIL (Global Interpreter Lock)?
Because CPython's memory manager mutates `ob_refcnt` on every single object access, making refcounting thread-safe with per-object locks would be slow and deadlock-prone. So CPython historically used a single process-wide mutex — the **GIL** — guaranteeing only **one OS thread executes Python bytecode at a time**.

- **I/O-bound code:** Before calling blocking C/OS syscalls (`socket.recv`, `file.read`, `time.sleep`, database drivers), CPython **releases the GIL** (`Py_BEGIN_ALLOW_THREADS`). Other threads run freely!
- **CPU-bound code:** Pure Python math/loops hold the GIL (switching every ~5ms via `sys.getswitchinterval()`), so threads **do not** parallelize across CPU cores — use `ProcessPoolExecutor` (separate OS processes, separate GILs).
- **Future note:** Python 3.13+ introduced experimental **free-threaded Python** (PEP 703, `--disable-gil`) using biased reference counting and deferred refcounting.

### How `asyncio` Works Under the Hood (vs Node.js)

```
+-------------------------------------------------------------------+
|                     Single-Threaded Event Loop                    |
|                                                                   |
|  [ Ready Queue (deque) ]  <---  [ Min-Heap Timers (heapq) ]       |
|            |                              ^                       |
|            v                              |                       |
|     Step Task/Coro  --->  OS Selector (epoll / kqueue / IOCP)     |
|     until `await`         waits for non-blocking sockets          |
+-------------------------------------------------------------------+
```

| Concept | Node.js (`libuv`) | Python (`asyncio`) |
| :--- | :--- | :--- |
| Event Loop Engine | `libuv` (C) — always running automatically | `asyncio.run()` starts a `SelectorEventLoop` (`epoll`/`kqueue`) explicitly |
| Async Unit | `Promise` (**eager** — starts running immediately when constructed) | Coroutine (**lazy** — calling `async def` returns a generator-like coroutine object; nothing runs until `await` or `asyncio.create_task()`) |
| Under-the-hood Suspension | V8 Promise reactions + microtask queue | Coroutine frame paused on heap (`yield` / `await` suspends stack frame without blocking OS thread) |
| Blocking Work Offload | `libuv` 4-thread pool (`UV_THREADPOOL_SIZE`) | `await asyncio.to_thread(fn)` (uses `ThreadPoolExecutor`) |
| Structured Concurrency | `Promise.all` (does not auto-cancel siblings) | `async with asyncio.TaskGroup()` (auto-cancels siblings on exception) |

**Try it in your IDE:** Read and run [`03_concurrency_and_async/03_mini_event_loop.py`](../03_concurrency_and_async/03_mini_event_loop.py) — it implements a real working event loop in ~60 lines of Python!

---

## 7. How Django Works Under the Hood (vs Express / NestJS)

### Request/Response Lifecycle
```
HTTP Request
  -> Gunicorn (WSGI) / Uvicorn (ASGI)
    -> WSGIHandler / ASGIHandler
      -> Middleware __call__ (INBOUND — outer to inner)
        -> URLResolver (pyshop/urls.py -> products/urls.py)
          -> View function / Class-Based View
            -> Django ORM QuerySet (lazy SQL builder -> DB driver)
          <- HttpResponse / JsonResponse
      <- Middleware __call__ (OUTBOUND — inner to outer, e.g. X-Process-Time-Ms)
  <- HTTP Response
```

### WSGI vs ASGI
- **WSGI (Sync):** One request occupies one worker thread/process until the response is returned (e.g., Gunicorn with `4` workers x `2` threads). Simple, rock-solid for standard CRUD apps.
- **ASGI (Async):** Supports `async def` views, WebSockets, and Server-Sent Events on a single `asyncio` event loop (e.g., Uvicorn).

### Django ORM Internals
1. **Metaclass Magic (`ModelBase`):** When Python defines `class Product(models.Model):`, Django's metaclass inspects all `Field` descriptors, builds `Product._meta` (schema metadata), and attaches the `Product.objects` manager.
2. **Lazy `QuerySet`:** Chaining `Product.objects.filter(stock__gt=0).order_by("price")` only clones an internal SQL AST (`sql.Query`). **Zero SQL hits the database** until you iterate, slice (`[:10]`), call `len()`, or `list()`.
3. **N+1 Query Elimination:**
   - `select_related("fk")` -> SQL `INNER/LEFT JOIN` (1 query for ForeignKey / OneToOne).
   - `prefetch_related("m2m_or_reverse_fk")` -> 2 SQL queries (`SELECT ... WHERE id IN (...)`) joined in Python memory.

**Try it in your IDE:** Inspect [`05_django_under_the_hood/products/tests.py`](../05_django_under_the_hood/products/tests.py) and run `make test-django` to see `assertNumQueries(1)` vs `assertNumQueries(4)` live.
