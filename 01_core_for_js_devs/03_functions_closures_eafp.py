"""Functions, *args/**kwargs, keyword-only args, closures, decorators, and EAFP."""

from __future__ import annotations

import functools
import time
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def retry(max_attempts: int = 3, delay_s: float = 0.0) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Production-style decorator (higher-order function, like JS wrapper)."""

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exc: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    last_exc = exc
                    if attempt < max_attempts and delay_s > 0:
                        time.sleep(delay_s)
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


def create_user(name: str, *, role: str = "viewer", active: bool = True) -> dict[str, Any]:
    """The `*` forces `role` and `active` to be passed by keyword (prevents boolean-arg bugs)."""
    return {"name": name, "role": role, "active": active}


def parse_positive_int(raw: str) -> int:
    """EAFP exception pattern: try/except/else/finally."""
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Expected integer string, got {raw!r}") from exc
    if value <= 0:
        raise ValueError(f"Expected positive integer, got {value}")
    return value


def demo() -> None:
    print("=== 1. Keyword-only Arguments ===")
    print(" ", create_user("Shafikul", role="admin", active=True))

    print("\n=== 2. Closure Late-Binding Gotcha (same as JS `var` in loops!) ===")
    buggy_fns = [lambda: i for i in range(3)]  # noqa: B023
    fixed_fns = [lambda i=i: i for i in range(3)]
    print("  buggy late-bound:", [fn() for fn in buggy_fns], "<- all 2!")
    print("  fixed early-bound:", [fn() for fn in fixed_fns])

    print("\n=== 3. Decorator (@retry) ===")
    attempts = {"count": 0}

    @retry(max_attempts=3)
    def flaky_call() -> str:
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise ConnectionError("transient timeout")
        return f"succeeded on attempt {attempts['count']}"

    print(" ", flaky_call())

    print("\n=== 4. EAFP Exception Chaining (`raise ... from exc`) ===")
    for sample in ["42", "-5", "abc"]:
        try:
            print(f"  parse_positive_int({sample!r}) -> {parse_positive_int(sample)}")
        except ValueError as err:
            print(f"  parse_positive_int({sample!r}) raised ValueError: {err}")


if __name__ == "__main__":
    demo()
