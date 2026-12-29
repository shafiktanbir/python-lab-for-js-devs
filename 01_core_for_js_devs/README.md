# 01 — Core Python for JavaScript/TypeScript Engineers

Covers video timestamps `00:00` – `03:01` (variables, types, strings, operators, control flow, lists, tuples, unpacking, dicts, functions, exceptions) without beginner filler.

## The 6 Gotchas That Bite JS Developers Immediately

1. **Empty collections are FALSY:** `bool([]) == False`, `bool({}) == False`, `bool("") == False`. In JS, `[]` and `{}` are truthy.
2. **`is` vs `==`:** `==` compares **values** (`__eq__`), even for lists and dicts (`[1, 2] == [1, 2]` is `True`!). `is` compares **memory identity** (`id(a) == id(b)`). Always use `is None` / `is not None`, never `== None`.
3. **Mutable default arguments:** In JS, `function add(x, arr = [])` creates a new array per call. In Python, `def add(x, arr=[]):` creates ONE list at function-definition time and mutates it across every call. Always use `arr: list | None = None`.
4. **No block scope for `if`/`for`:** Variables assigned inside `for` or `if` leak into the enclosing function scope (like JS `var`).
5. **EAFP over LBYL:** Python prefers *"Easier to Ask Forgiveness than Permission"* (`try: val = d[k] except KeyError:`) over *"Look Before You Leap"* (`if k in d:`), especially when race conditions exist (files, dicts, attributes).
6. **Closures capture variables by reference (late binding):** Just like `var` in JS `for` loops! Capture loop values explicitly via default args (`lambda x, i=i: ...`).

## Files
- `01_types_mutability_gotchas.py` — Truthiness, `is` vs `==`, mutable default trap, slicing, f-strings
- `02_collections_comprehensions.py` — Lists, tuples, sets, dicts, star unpacking, comprehensions vs `.map/.filter`
- `03_functions_closures_eafp.py` — `*args/**kwargs`, keyword-only params, decorators, EAFP exception handling
- `practice_01.py` — Hands-on katas with built-in self-tests (`make practice-01`)

---
**Reading Sequence:** [← Internals Guide](../docs/PYTHON_INTERNALS_FOR_JS_DEVS.md) | [Index](../README.md) | [Next: 02 OOP & CPython Internals →](../02_oop_and_python_internals/README.md) *(60-min express: jump to [03 Concurrency →](../03_concurrency_and_async/README.md))*
