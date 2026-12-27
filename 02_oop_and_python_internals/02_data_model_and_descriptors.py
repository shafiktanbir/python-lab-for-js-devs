"""Python Data Model: Dunder protocols, Context Managers, Generators, and Descriptors."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import overload


class PositiveNumber:
    """A Data Descriptor — the exact mechanism behind @property and Django ORM Field classes."""

    def __set_name__(self, owner: type, name: str) -> None:
        self.private_name = f"_{name}"

    @overload
    def __get__(self, instance: None, owner: type) -> PositiveNumber: ...

    @overload
    def __get__(self, instance: object, owner: type) -> float: ...

    def __get__(self, instance: object | None, owner: type) -> float | PositiveNumber:
        if instance is None:
            return self
        val: float = getattr(instance, self.private_name)
        return val

    def __set__(self, instance: object, value: float) -> None:
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"{self.private_name[1:]} must be a non-negative number, got {value!r}")
        setattr(instance, self.private_name, float(value))


class Money:
    """Dunder methods let custom classes integrate natively with +, ==, <, and repr()."""

    amount = PositiveNumber()

    def __init__(self, amount: float, currency: str = "USD") -> None:
        self.amount = amount
        self.currency = currency.upper()

    def __add__(self, other: Money) -> Money:
        if not isinstance(other, Money) or self.currency != other.currency:
            raise TypeError(f"Cannot add {self.currency} and {getattr(other, 'currency', type(other))}")
        return Money(round(self.amount + other.amount, 2), self.currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __repr__(self) -> str:
        return f"Money({self.amount:.2f}, {self.currency!r})"


@contextmanager
def timed_block(label: str) -> Iterator[dict[str, float]]:
    """Context manager (`with` statement) — deterministic setup/teardown like try/finally."""
    stats: dict[str, float] = {}
    start = time.perf_counter()
    try:
        yield stats
    finally:
        stats["elapsed_ms"] = (time.perf_counter() - start) * 1000
        print(f"  [timer] {label}: {stats['elapsed_ms']:.3f} ms")


def batch_stream(items: list[int], size: int) -> Iterator[list[int]]:
    """Generator function (`yield`) — lazy streaming like JS `function*`."""
    for idx in range(0, len(items), size):
        yield items[idx : idx + size]


def demo() -> None:
    print("=== 1. Descriptor Validation + Operator Overloading ===")
    total = Money(19.99) + Money(5.01)
    print(f"  Money(19.99) + Money(5.01) = {total}")
    try:
        Money(-10)
    except ValueError as err:
        print(f"  Descriptor rejected invalid value: {err}")

    print("\n=== 2. Context Manager (`with`) ===")
    with timed_block("sum 100k ints"):
        _ = sum(range(100_000))

    print("\n=== 3. Lazy Generator Pipeline (`yield`) ===")
    batches = list(batch_stream(list(range(1, 8)), size=3))
    print(f"  batches of 3: {batches}")


if __name__ == "__main__":
    demo()
