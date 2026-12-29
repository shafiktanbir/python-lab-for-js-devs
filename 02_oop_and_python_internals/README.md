# 02 — OOP & Python Under the Hood (CPython Internals)

Covers video timestamps `03:01` – `03:55` (Classes, Constructors, Inheritance, Modules, Packages, `pathlib`) plus the CPython internals every senior engineer should know.

## How CPython Actually Executes Your Code

```
source.py  -->  Lexer/Parser  -->  AST  -->  Compiler  -->  Bytecode (.pyc)  -->  CPython VM (ceval.c)
```

Unlike V8 (which JIT-compiles JS hot paths into native machine code), CPython compiles source into stack-based **bytecode** and interprets it in a C evaluation loop (`_PyEval_EvalFrameDefault`). Use `dis.dis(fn)` to inspect the exact opcodes!

## Memory Model (vs V8 Garbage Collector)

- **Primary mechanism: Reference Counting (`PyObject.ob_refcnt`).** The moment an object's refcount hits `0`, it is freed *immediately* (deterministic destruction, unlike V8's mark-and-sweep).
- **Secondary mechanism: Cyclic Garbage Collector (`gc` module).** Handles reference cycles (`a.ref = b; b.ref = a`) that refcounting alone cannot free.
- **`__slots__`:** By default, every instance stores attributes in a per-object `__dict__` hash table. Defining `__slots__` replaces `__dict__` with fixed C-struct-like slots, slashing memory overhead by ~40–60% for millions of objects.

## The Secret Behind `@property`, Methods, and Django ORM Fields: **Descriptors**

Any object implementing `__get__`, `__set__`, or `__delete__` is a **Descriptor**.
When you access `product.price` in Django or a `@property` in Python, CPython's attribute lookup invokes `descriptor.__get__(instance, owner)`.

## Files
- `01_bytecode_and_memory.py` — `dis.dis()`, `sys.getrefcount`, cyclic GC, `__slots__` memory comparison
- `02_data_model_and_descriptors.py` — Dunder methods, context managers (`with`), custom `PositiveNumber` descriptor
- `03_oop_mro_dataclasses.py` — `@dataclass`, `typing.Protocol` (TypeScript interfaces!), C3 MRO, `pathlib`
- `practice_02.py` — Hands-on katas (`make practice-02`)

---
**Reading Sequence:** [← 01 Core Python](../01_core_for_js_devs/README.md) | [Index](../README.md) | [Next: 03 Concurrency & Async →](../03_concurrency_and_async/README.md)
