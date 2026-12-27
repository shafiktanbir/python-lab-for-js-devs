"""Verification tests for Practice Kata 04 (`make practice-04`)."""

from __future__ import annotations

from decimal import Decimal

from django.test import TestCase

from .models import Category, Product
from .practice_04 import decrement_stock_atomically, list_categories_with_product_names


class Practice04DjangoKataTests(TestCase):
    def setUp(self) -> None:
        hw = Category.objects.create(name="Hardware")
        books = Category.objects.create(name="Books")
        self.keyboard = Product.objects.create(
            name="Keyboard", price=Decimal("99.00"), stock=5, category=hw
        )
        Product.objects.create(name="Mouse", price=Decimal("49.50"), stock=10, category=hw)
        Product.objects.create(name="Fluent Python", price=Decimal("55.00"), stock=3, category=books)

    def test_prefetch_related_uses_exactly_two_queries(self) -> None:
        with self.assertNumQueries(2):
            result = list_categories_with_product_names()
        self.assertEqual(
            result,
            {"Books": ["Fluent Python"], "Hardware": ["Keyboard", "Mouse"]},
        )

    def test_atomic_stock_decrement_and_guard(self) -> None:
        remaining = decrement_stock_atomically(self.keyboard.id, 3)
        self.assertEqual(remaining, 2)
        self.keyboard.refresh_from_db()
        self.assertEqual(self.keyboard.stock, 2)

        with self.assertRaises(ValueError):
            decrement_stock_atomically(self.keyboard.id, 10)
