"""Practice Kata 01 — Core Python for JS Devs.

Run `make practice-01` (or `python 01_core_for_js_devs/practice_01.py`).
Replace each `raise NotImplementedError` with your solution until all assertions pass.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def normalize_tags(raw_tags: list[str]) -> list[str]:
    """Strip whitespace, lowercase, drop empty strings, and dedupe while preserving order.

    Example:
        [" Python ", "js", "", "PYTHON", "  django"] -> ["python", "js", "django"]
    """
    raise NotImplementedError("TODO: Implement normalize_tags")


def safe_get(data: dict[str, Any], path: str, default: Any = None) -> Any:
    """Safely traverse nested dicts using a dot-separated path (like JS optional chaining `a?.b?.c`).

    Example:
        safe_get({"user": {"profile": {"name": "Ada"}}}, "user.profile.name") -> "Ada"
        safe_get({"user": {}}, "user.profile.name", "unknown") -> "unknown"
    """
    raise NotImplementedError("TODO: Implement safe_get")


def memoize(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Write a simple decorator that caches results by positional args tuple."""
    raise NotImplementedError("TODO: Implement memoize")


def _run_checks() -> None:
    assert normalize_tags([" Python ", "js", "", "PYTHON", "  django"]) == [
        "python",
        "js",
        "django",
    ]
    assert safe_get({"a": {"b": {"c": 42}}}, "a.b.c") == 42
    assert safe_get({"a": {}}, "a.b.c", "fallback") == "fallback"

    calls = 0

    @memoize
    def slow_double(n: int) -> int:
        nonlocal calls
        calls += 1
        return n * 2

    assert slow_double(5) == 10
    assert slow_double(5) == 10
    assert calls == 1
    print("PASS: Practice 01 all katas solved!")


if __name__ == "__main__":
    _run_checks()
