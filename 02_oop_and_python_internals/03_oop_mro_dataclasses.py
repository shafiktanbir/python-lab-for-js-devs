"""Modern Python OOP: @dataclass, typing.Protocol (TS interfaces), C3 MRO, and pathlib."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


class Notifier(Protocol):
    """Structural interface — identical mental model to a TypeScript `interface`."""

    def send(self, recipient: str, body: str) -> str: ...


@dataclass(frozen=True, slots=True)
class Order:
    """Immutable value object with auto-generated __init__, __repr__, __eq__, and __hash__."""

    order_id: str
    subtotal: float
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def total_with_tax(self) -> float:
        return round(self.subtotal * 1.1, 2)


class EmailNotifier:
    """Does NOT inherit from Notifier — satisfies it structurally (duck typing + mypy safe)."""

    def send(self, recipient: str, body: str) -> str:
        return f"EMAIL -> {recipient}: {body}"


def dispatch_receipt(order: Order, notifier: Notifier, recipient: str) -> str:
    return notifier.send(recipient, f"Order {order.order_id} total=${order.total_with_tax:.2f}")


# --- C3 Linearization (MRO) Demo ---
class Base:
    def trace(self) -> list[str]:
        return ["Base"]


class Left(Base):
    def trace(self) -> list[str]:
        return ["Left", *super().trace()]


class Right(Base):
    def trace(self) -> list[str]:
        return ["Right", *super().trace()]


class Diamond(Left, Right):
    def trace(self) -> list[str]:
        return ["Diamond", *super().trace()]


def demo() -> None:
    print("=== 1. @dataclass + typing.Protocol ===")
    order = Order(order_id="ORD-101", subtotal=100.0, tags=("express",))
    print(" ", dispatch_receipt(order, EmailNotifier(), "dev@example.com"))

    print("\n=== 2. C3 Method Resolution Order (Diamond Inheritance) ===")
    d = Diamond()
    print("  MRO classes:", [cls.__name__ for cls in Diamond.__mro__])
    print("  super() chain:", d.trace())

    print("\n=== 3. pathlib (Modern replacement for os.path / Node `path`) ===")
    here = Path(__file__).resolve()
    py_files = sorted(p.name for p in here.parent.glob("*.py"))
    print(f"  Current file: {here.name} | Siblings: {py_files}")


if __name__ == "__main__":
    demo()
