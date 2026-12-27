from __future__ import annotations

import pytest
from conftest import load_lab_module


def test_slots_uses_less_memory_than_dict() -> None:
    mod = load_lab_module("02_oop_and_python_internals/01_bytecode_and_memory.py")
    dict_bytes, slot_bytes = mod.compare_slots_memory()
    assert slot_bytes < dict_bytes


def test_descriptor_and_money_dunders() -> None:
    mod = load_lab_module("02_oop_and_python_internals/02_data_model_and_descriptors.py")
    assert mod.Money(10.50) + mod.Money(4.50) == mod.Money(15.00)
    with pytest.raises(ValueError):
        mod.Money(-1.0)
    assert list(mod.batch_stream([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]


def test_dataclass_protocol_and_c3_mro() -> None:
    mod = load_lab_module("02_oop_and_python_internals/03_oop_mro_dataclasses.py")
    order = mod.Order(order_id="ORD-1", subtotal=200.0)
    msg = mod.dispatch_receipt(order, mod.EmailNotifier(), "a@b.com")
    assert "220.00" in msg
    assert mod.Diamond().trace() == ["Diamond", "Left", "Right", "Base"]
