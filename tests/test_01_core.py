from __future__ import annotations

import pytest
from conftest import load_lab_module


def test_safe_vs_buggy_default_args() -> None:
    mod = load_lab_module("01_core_for_js_devs/01_types_mutability_gotchas.py")
    assert mod.safe_append(1) == [1]
    assert mod.safe_append(2) == [2]
    assert mod.convert_weight(100, "L") == (45.36, "KG")
    with pytest.raises(ValueError):
        mod.convert_weight(100, "X")


def test_collections_and_emoji_converter() -> None:
    mod = load_lab_module("01_core_for_js_devs/02_collections_comprehensions.py")
    assert mod.convert_emojis("Ship it :fire: :)") == "Ship it 🔥 🙂"
    assert mod.dedupe_preserve_order([3, 1, 2, 3, 1, 4]) == [3, 1, 2, 4]
    grouped = mod.group_by_role(
        [
            {"name": "Ada", "role": "eng"},
            {"name": "Linus", "role": "eng"},
            {"name": "Grace", "role": "lead"},
        ]
    )
    assert grouped == {"eng": ["Ada", "Linus"], "lead": ["Grace"]}


def test_retry_decorator_and_eafp() -> None:
    mod = load_lab_module("01_core_for_js_devs/03_functions_closures_eafp.py")
    attempts = 0

    @mod.retry(max_attempts=3)
    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise RuntimeError("boom")
        return "ok"

    assert flaky() == "ok"
    assert attempts == 2
    assert mod.parse_positive_int(" 42 ") == 42
    with pytest.raises(ValueError):
        mod.parse_positive_int("-3")
