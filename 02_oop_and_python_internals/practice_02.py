"""Practice Kata 02 — Descriptors, Context Managers, and Generators.

Run `make practice-02` (or `python 02_oop_and_python_internals/practice_02.py`).
Each exercise is checked independently — turn every [TODO] into [PASS]!
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from contextlib import contextmanager


class NonEmptyString:
    """Descriptor that strips whitespace and rejects empty strings with ValueError.

    Must return `self` when accessed on the class (`UserProfile.username`) and isolate
    values per instance (store on `instance`, never on `self`).
    """

    def __set_name__(self, owner: type, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, instance: object | None, owner: type) -> str | NonEmptyString:
        raise NotImplementedError("TODO: Implement __get__ (handle instance is None)")

    def __set__(self, instance: object, value: str) -> None:
        raise NotImplementedError("TODO: Implement __set__ (strip & reject empty)")


class UserProfile:
    username = NonEmptyString()

    def __init__(self, username: str) -> None:
        self.username = username


@contextmanager
def temporary_override(mapping: dict[str, str], key: str, value: str) -> Iterator[None]:
    """Context manager that temporarily sets `mapping[key] = value`, then restores original state
    (or deletes `key` if it didn't exist) — even if the `with` block raises an exception!
    """
    raise NotImplementedError("TODO: Implement temporary_override with try/finally")


def running_average(numbers: list[float]) -> Iterator[float]:
    """Yield the running average after each number in `numbers` (lazy generator).

    Example:
        list(running_average([10, 20, 30])) -> [10.0, 15.0, 20.0]
    """
    raise NotImplementedError("TODO: Implement running_average generator")


def _check_descriptor() -> None:
    assert isinstance(UserProfile.username, NonEmptyString)
    u1 = UserProfile("  shafikul  ")
    u2 = UserProfile("ada")
    assert u1.username == "shafikul"
    assert u2.username == "ada"
    try:
        UserProfile("   ")
        raise AssertionError("Expected ValueError for empty username")
    except ValueError:
        pass


def _check_context_manager() -> None:
    env = {"MODE": "prod"}
    with temporary_override(env, "MODE", "test"):
        assert env["MODE"] == "test"
    assert env["MODE"] == "prod"

    try:
        with temporary_override(env, "TEMP_KEY", "123"):
            assert env["TEMP_KEY"] == "123"
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    assert "TEMP_KEY" not in env


def _check_generator() -> None:
    assert list(running_average([10, 20, 30])) == [10.0, 15.0, 20.0]


def _run_checks() -> None:
    checks = [
        ("NonEmptyString descriptor", _check_descriptor),
        ("temporary_override context manager", _check_context_manager),
        ("running_average generator", _check_generator),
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
