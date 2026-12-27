"""Practice Kata 02 — OOP, Descriptors, Context Managers, and Generators.

Run `make practice-02` (or `python 02_oop_and_python_internals/practice_02.py`).
"""

from __future__ import annotations

from collections.abc import Iterator


class NonEmptyString:
    """Descriptor that strips whitespace and rejects empty strings with ValueError."""

    def __set_name__(self, owner: type, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, instance: object | None, owner: type) -> str | NonEmptyString:
        raise NotImplementedError("TODO: Implement __get__")

    def __set__(self, instance: object, value: str) -> None:
        raise NotImplementedError("TODO: Implement __set__ (strip & reject empty)")


class UserProfile:
    username = NonEmptyString()

    def __init__(self, username: str) -> None:
        self.username = username


def running_average(numbers: list[float]) -> Iterator[float]:
    """Yield the running average after each number in `numbers` (lazy generator).

    Example:
        list(running_average([10, 20, 30])) -> [10.0, 15.0, 20.0]
    """
    raise NotImplementedError("TODO: Implement running_average generator")


def _run_checks() -> None:
    u = UserProfile("  shafikul  ")
    assert u.username == "shafikul"
    try:
        UserProfile("   ")
        raise AssertionError("Expected ValueError for empty username")
    except ValueError:
        pass

    assert list(running_average([10, 20, 30])) == [10.0, 15.0, 20.0]
    print("PASS: Practice 02 all katas solved!")


if __name__ == "__main__":
    _run_checks()
