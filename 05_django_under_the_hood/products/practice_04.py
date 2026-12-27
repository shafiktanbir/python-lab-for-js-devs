"""Practice Kata 04 — Production Django ORM & Transactions.

Run `make practice-04` to check your solutions.
Replace each `raise NotImplementedError` with your implementation until all tests pass.
"""

from __future__ import annotations

from django.db import transaction
from django.db.models import F

from .models import Category, Product


def list_categories_with_product_names() -> dict[str, list[str]]:
    """Return `{category_name: [product_name, ...]}` using at most 2 SQL queries.

    Hint: Use `Category.objects.prefetch_related("products")`.
    """
    _ = Category
    raise NotImplementedError("TODO: Implement using prefetch_related('products')")


def decrement_stock_atomically(product_id: int, quantity: int) -> int:
    """Atomically decrement `Product.stock` by `quantity` inside `transaction.atomic()`.

    Requirements:
    - Raise `ValueError` if `quantity <= 0`.
    - Use `select_for_update()` (or atomic `F('stock')` update with `stock__gte=quantity`)
      to prevent race conditions / negative stock.
    - Raise `ValueError("Insufficient stock")` if stock is too low.
    - Return the updated integer stock count.
    """
    _ = (transaction, F, Product)
    raise NotImplementedError("TODO: Implement atomic stock decrement")
