# 05 — How Django Works Under the Hood (PyShop Lab)

Covers video Project 3 (`04:58` – `06:14`) plus the backend architecture concepts a senior JS/Node engineer needs immediately.

## Django vs Express.js / NestJS Mental Model

| Layer | Express / NestJS | Django |
| :--- | :--- | :--- |
| Server Interface | Node `http.Server` (single-threaded event loop) | **WSGI** (sync, e.g., Gunicorn workers) or **ASGI** (async, e.g., Uvicorn) |
| Middleware | `(req, res, next)` pipeline | **Onion model** (`__call__(request)` wraps `get_response(request)`) — see [`pyshop/middleware.py`](./pyshop/middleware.py) |
| Routing | `app.get('/products', handler)` | `urlpatterns` in `urls.py` delegating to app-level `products/urls.py` |
| Controllers / Views | Controller / Route handler | **View** (`views.py`) — Django calls it **MVT** (Model-View-Template) |
| ORM | Prisma / TypeORM / Drizzle | **Django ORM** — Active Record pattern with **lazy `QuerySet` evaluation** |
| Migrations | `prisma migrate` | `python manage.py makemigrations` + `migrate` (declarative diff of `models.py`) |

## The #1 Django Production Pitfall: Lazy QuerySets & N+1 Queries

In Django, `Product.objects.all()` executes **ZERO** SQL queries until you iterate, slice, or call `list()` on it.
If you then access `product.category.name` inside a loop for 50 products:
- **Naive (`Product.objects.all()`):** Runs `1 + 50 = 51` SQL queries (classic N+1 disaster!).
- **Optimized (`Product.objects.select_related("category")`):** Runs **1 single SQL `INNER JOIN`** query!

Run `make test-django` to watch `assertNumQueries(1)` vs `assertNumQueries(N + 1)` prove this live in [`products/tests.py`](./products/tests.py).

## Run Locally

```bash
make django-run
# Visit:
#   http://127.0.0.1:8000/products/
#   http://127.0.0.1:8000/products/api/
# Inspect the `X-Process-Time-Ms` response header injected by RequestTimingMiddleware!
```

---
**Reading Sequence:** [← 04 Applied Projects](../04_applied_projects/README.md) | [Index](../README.md) | [Next: 06 Production FastAPI Backend →](../06_production_backend_simulation/README.md)
