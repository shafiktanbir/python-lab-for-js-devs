"""Django tests proving middleware headers, JSON responses, and N+1 query elimination."""

from __future__ import annotations

from decimal import Decimal

from django.test import TestCase

from .models import Category, Product


class ProductAPITests(TestCase):
    def setUp(self) -> None:
        hw = Category.objects.create(name="Hardware")
        books = Category.objects.create(name="Books")
        Product.objects.create(name="Keyboard", price=Decimal("99.00"), stock=10, category=hw)
        Product.objects.create(name="Mouse", price=Decimal("49.50"), stock=25, category=hw)
        Product.objects.create(name="Fluent Python", price=Decimal("55.00"), stock=7, category=books)

    def test_custom_timing_middleware_attaches_header(self) -> None:
        resp = self.client.get("/products/api/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("X-Process-Time-Ms", resp.headers)

    def test_optimized_endpoint_uses_single_query(self) -> None:
        # select_related("category") joins Category in 1 SQL query regardless of row count!
        with self.assertNumQueries(1):
            resp = self.client.get("/products/api/")
        data = resp.json()
        self.assertEqual(data["count"], 3)
        self.assertEqual(data["products"][0]["category"], "Hardware")

    def test_naive_endpoint_triggers_n_plus_1_queries(self) -> None:
        # 1 query for products + 3 separate queries for each product.category = 4 queries!
        with self.assertNumQueries(4):
            resp = self.client.get("/products/api/naive/")
        self.assertEqual(resp.status_code, 200)
