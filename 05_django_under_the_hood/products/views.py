"""Views demonstrating Django MVT, safe HTML escaping, Decimal precision, and ORM N+1 prevention."""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.html import escape

from .models import Product


def index(request: HttpRequest) -> HttpResponse:
    """Simple HTML overview using select_related + explicit HTML escaping (prevents XSS)."""
    products = Product.objects.select_related("category").all()
    items_html = "".join(
        f"<li><strong>{escape(p.name)}</strong> ({escape(p.category.name)}) "
        f"— ${escape(str(p.price))} [stock: {p.stock}]</li>"
        for p in products
    )
    body = f"<h1>PyShop Products</h1><ul>{items_html or '<li>No products yet.</li>'}</ul>"
    return HttpResponse(body)


def api_list_products(request: HttpRequest) -> JsonResponse:
    """Optimized JSON endpoint: 1 SQL query via `select_related('category')`, exact Decimal string."""
    products = Product.objects.select_related("category").all()
    payload = [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category.name,
            "price": str(p.price),  # Keep Decimal exact (never float() for currency!)
            "stock": p.stock,
        }
        for p in products
    ]
    return JsonResponse({"count": len(payload), "products": payload})


def api_list_products_naive(request: HttpRequest) -> JsonResponse:
    """ANTI-PATTERN for lab comparison: triggers 1 + N SQL queries!"""
    products = Product.objects.all()
    payload = [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category.name,  # <-- Fires a separate SELECT per row!
            "price": str(p.price),
            "stock": p.stock,
        }
        for p in products
    ]
    return JsonResponse({"count": len(payload), "products": payload})
