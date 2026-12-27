"""Collections, unpacking, comprehensions, and generator expressions vs JS Array methods."""

from __future__ import annotations

from collections import Counter, defaultdict

EMOJI_MAP: dict[str, str] = {
    ":)": "🙂",
    ":(": "🙁",
    "<3": "❤️",
    ":fire:": "🔥",
}


def convert_emojis(message: str) -> str:
    """Video exercise (Emoji Converter) written idiomatically with dict.get()."""
    return " ".join(EMOJI_MAP.get(word, word) for word in message.split())


def dedupe_preserve_order(items: list[int]) -> list[int]:
    """Python 3.7+ dicts preserve insertion order — O(n) dedupe in one line."""
    return list(dict.fromkeys(items))


def group_by_role(users: list[dict[str, str]]) -> dict[str, list[str]]:
    """Group records without manual `if (!acc[key]) acc[key] = []` boilerplate."""
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for user in users:
        grouped[user["role"]].append(user["name"])
    return dict(grouped)


def demo() -> None:
    print("=== 1. Star Unpacking (like JS rest/spread ...rest) ===")
    first, *middle, last = [10, 20, 30, 40, 50]
    print(f"  first={first}, middle={middle}, last={last}")

    # Dict merge (Python 3.9+ | operator, like JS { ...a, ...b })
    defaults = {"host": "localhost", "port": 8000, "debug": False}
    overrides = {"port": 9000, "debug": True}
    config = defaults | overrides
    print(f"  merged config: {config}")

    print("\n=== 2. Comprehensions vs JS .filter().map() ===")
    nums = range(1, 11)
    # Eager list comprehension
    even_squares = [n * n for n in nums if n % 2 == 0]
    # Dict comprehension
    square_lookup = {n: n * n for n in range(1, 6)}
    # Lazy generator expression (O(1) memory — no intermediate array allocated!)
    total_even_squares = sum(n * n for n in nums if n % 2 == 0)
    print(f"  even_squares: {even_squares}")
    print(f"  square_lookup: {square_lookup}")
    print(f"  total_even_squares (lazy): {total_even_squares}")

    print("\n=== 3. Tuples (Immutable, Hashable — usable as dict keys!) ===")
    grid_prices: dict[tuple[int, int], float] = {(0, 0): 12.5, (1, 2): 99.0}
    print(f"  coord (1, 2) price: {grid_prices[(1, 2)]}")

    print("\n=== 4. Counter, defaultdict & Emoji Converter ===")
    print("  dedupe:", dedupe_preserve_order([3, 1, 2, 3, 2, 4]))
    print("  word freq:", Counter("to be or not to be".split()).most_common(2))
    print("  emoji:", convert_emojis("Python is :fire: :)"))


if __name__ == "__main__":
    demo()
