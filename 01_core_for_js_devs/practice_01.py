"""Practice Kata 01 — Core Python for JS Devs.

Run `make practice-01` (or `python 01_core_for_js_devs/practice_01.py`).
Each exercise is checked independently — turn every [TODO] into [PASS]!
"""

from __future__ import annotations

import sys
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

    Must preserve falsy leaf values (`0`, `False`, `""`) and handle non-dict intermediates cleanly.
    """
    raise NotImplementedError("TODO: Implement safe_get")


def memoize(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Write a decorator that caches results by positional args tuple — including `None` results!"""
    raise NotImplementedError("TODO: Implement memoize")


def _check_normalize_tags() -> None:
    assert normalize_tags([" Python ", "js", "", "PYTHON", "  django"]) == [
        "python",
        "js",
        "django",
    ]


def _check_safe_get() -> None:
    assert safe_get({"a": {"b": {"c": 42}}}, "a.b.c") == 42
    assert safe_get({"a": {"count": 0, "flag": False}}, "a.count", 99) == 0
    assert safe_get({"a": {"count": 0, "flag": False}}, "a.flag", True) is False
    assert safe_get({"a": "not-a-dict"}, "a.b.c", "fallback") == "fallback"
    assert safe_get({"a": {}}, "a.b.c", "fallback") == "fallback"


def _check_memoize() -> None:
    calls = 0

    @memoize
    def maybe_none(n: int) -> int | None:
        nonlocal calls
        calls += 1
        return None if n == 0 else n * 2

    assert maybe_none(5) == 10
    assert maybe_none(5) == 10
    assert maybe_none(0) is None
    assert maybe_none(0) is None
    assert calls == 2, f"Expected 2 calls (caching None too), got {calls}"


def _run_checks() -> None:
    checks = [
        ("normalize_tags", _check_normalize_tags),
        ("safe_get", _check_safe_get),
        ("memoize", _check_memoize),
    ]
    passed = 0
    for name, fn in checks:
        try:
            fn()
            print(f"  [PASS] {name}")
            passed += 1
        except NotImplementedError as err:
            print(f"  [TODO] {name} — {err}")
        except AssertionError as err:
            print(f"  [FAIL] {name} — {err}")
    print(f"\nScore: {passed}/{len(checks)} solved")
    sys.exit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    _run_checks()
