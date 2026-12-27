"""Inspect CPython bytecode (dis), reference counting, cyclic GC, and __slots__ memory."""

from __future__ import annotations

import dis
import gc
import sys
import tracemalloc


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


def compare_slots_memory(count: int = 5_000) -> tuple[int, int]:
    """Measure real heap footprint with tracemalloc (avoids forcing lazy __dict__ creation on 3.11+)."""
    tracemalloc.start()
    tracemalloc.clear_traces()
    dict_objs = [PointDict(float(i), float(i + 1)) for i in range(count)]
    dict_bytes, _ = tracemalloc.get_traced_memory()
    del dict_objs

    tracemalloc.clear_traces()
    slot_objs = [PointSlots(float(i), float(i + 1)) for i in range(count)]
    slot_bytes, _ = tracemalloc.get_traced_memory()
    del slot_objs
    tracemalloc.stop()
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

    print("\n=== 4. __dict__ vs __slots__ Real Heap Footprint (5,000 instances via tracemalloc) ===")
    dict_bytes, slot_bytes = compare_slots_memory(5_000)
    saved_pct = (1 - slot_bytes / dict_bytes) * 100
    print(f"  PointDict  (5k objs): {dict_bytes:,} bytes")
    print(f"  PointSlots (5k objs): {slot_bytes:,} bytes  (~{saved_pct:.1f}% less heap memory)")


if __name__ == "__main__":
    demo()
