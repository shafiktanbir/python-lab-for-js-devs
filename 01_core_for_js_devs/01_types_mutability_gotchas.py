"""Core Python types, truthiness, identity vs equality, and mutability traps for JS devs."""

from __future__ import annotations


def buggy_append(item: int, bucket: list[int] = []) -> list[int]:  # noqa: B006
    """ANTI-PATTERN: Default list is created ONCE at def-time, shared across calls."""
    bucket.append(item)
    return bucket


def safe_append(item: int, bucket: list[int] | None = None) -> list[int]:
    """IDIOMATIC: Create a fresh list per call when None."""
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def convert_weight(value: float, unit: str) -> tuple[float, str]:
    """Video exercise (Weight Converter) upgraded with clean types and ValueError."""
    normalized = unit.strip().upper()
    if normalized == "L":
        return round(value * 0.45359237, 2), "KG"
    if normalized == "K":
        return round(value / 0.45359237, 2), "LBS"
    raise ValueError(f"Unsupported unit {unit!r}; expected 'L' or 'K'.")


def demo() -> None:
    print("=== 1. Truthiness (JS [] and {} are truthy; Python's are FALSY) ===")
    for val in [0, 0.0, "", [], {}, set(), None, [0], {"a": 1}]:
        print(f"  bool({val!r:10}) -> {bool(val)}")

    print("\n=== 2. Value Equality (==) vs Object Identity (is) ===")
    a = [1, 2, 3]
    b = [1, 2, 3]
    print(f"  a == b: {a == b}  (JS [1,2,3] === [1,2,3] is false!)")
    print(f"  a is b: {a is b}  (different objects in memory: {id(a)} vs {id(b)})")

    print("\n=== 3. Mutable Default Argument Trap ===")
    print("  buggy_append(1):", buggy_append(1))
    print("  buggy_append(2):", buggy_append(2), "<- leaked state from call #1!")
    print("  safe_append(1): ", safe_append(1))
    print("  safe_append(2): ", safe_append(2))

    print("\n=== 4. Strings, Slicing & f-strings ===")
    text = "PythonForJSDevs"
    print(f"  text[::-1] (reverse): {text[::-1]}")
    print(f"  text[6:9]: {text[6:9]!r}")
    pi = 3.14159265
    print(f"  Formatted number: {pi:.3f} | debug syntax: {len(text)=}")

    print("\n=== 5. Division Operators (No accidental float-vs-int surprises) ===")
    print(f"  7 / 2  = {7 / 2}   (true float division)")
    print(f"  7 // 2 = {7 // 2}     (floor division)")
    print(f"  -7 // 2 = {-7 // 2}   (floors toward -inf, unlike JS Math.trunc!)")
    print(f"  2 ** 10 = {2**10}  (arbitrary-precision int — no MAX_SAFE_INTEGER!)")


if __name__ == "__main__":
    demo()
