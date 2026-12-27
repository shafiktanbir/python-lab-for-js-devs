"""Inspect CPython bytecode (dis), reference counting, cyclic GC, and __slots__ memory."""

from __future__ import annotations

import dis
import gc
import sys


class PointDict:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y


class PointSlots:
    __slots__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y


def compute_discount(price: float, rate: float) -> float:
    return price * (1.0 - rate)


def compare_slots_memory() -> tuple[int, int]:
    """Return total byte size (object + __dict__) for PointDict vs PointSlots."""
    p_dict = PointDict(1.0, 2.0)
    p_slot = PointSlots(1.0, 2.0)
    dict_bytes = sys.getsizeof(p_dict) + sys.getsizeof(p_dict.__dict__)
    slot_bytes = sys.getsizeof(p_slot)
    return dict_bytes, slot_bytes


def demo() -> None:
    print("=== 1. CPython Bytecode Inspection (`dis.dis`) ===")
    dis.dis(compute_discount)

    print("\n=== 2. Reference Counting (`sys.getrefcount`) ===")
    payload = {"user": "shafikul"}
    # getrefcount itself adds +1 temporary ref for its argument
    print(f"  initial refcount (incl. temp arg): {sys.getrefcount(payload)}")
    alias = payload
    print(f"  after alias = payload:             {sys.getrefcount(payload)}")
    del alias
    print(f"  after del alias:                   {sys.getrefcount(payload)}")

    print("\n=== 3. Cyclic Reference Collection (`gc`) ===")
    a: dict[str, object] = {}
    b: dict[str, object] = {}
    a["peer"] = b
    b["peer"] = a
    del a, b
    collected = gc.collect()
    print(f"  gc.collect() freed {collected} cyclic objects")

    print("\n=== 4. __dict__ vs __slots__ Memory Footprint ===")
    dict_bytes, slot_bytes = compare_slots_memory()
    print(f"  PointDict  (obj + __dict__): {dict_bytes} bytes")
    print(f"  PointSlots (fixed slots):    {slot_bytes} bytes")


if __name__ == "__main__":
    demo()
