# 06 — Production Backend Simulation (FastAPI + Pydantic v2 + Async SQLAlchemy + Redis Worker)

A modern Python async backend architecture mapped directly from a senior Node.js/TypeScript stack:

| Node.js / TS Stack | This Production Simulation Lab |
| :--- | :--- |
| Express / Hono / NestJS | **FastAPI** (ASGI + OpenAPI auto-docs at `/docs`) |
| Zod | **Pydantic v2** (`schemas.py` — Rust-backed runtime validation) |
| Prisma / Drizzle | **Async SQLAlchemy 2.0** (`database.py` + `models.py` — `sqlite+aiosqlite` locally, `postgresql+asyncpg` in Docker) |
| BullMQ + Redis | **Async Job Queue + Worker** (`queue.py` — `InMemoryJobQueue` for fast tests, `RedisJobQueue` for production) |
| NestJS DI / Middleware | **FastAPI `Depends()`** + `lifespan` context manager |

## Run Locally (Zero Docker Needed)

```bash
# 1. Start the FastAPI ASGI server (http://127.0.0.1:8001/docs)
make fastapi-run

# 2. Run the automated async API + DB + Worker integration tests
.venv/bin/pytest tests/test_06_production_backend.py -v

# 3. Solve Practice Kata 05 (Pydantic validator + Idempotent Order API + Background Job)
make practice-05
```

## Full Multi-Container Simulation (PostgreSQL + Redis + FastAPI)

```bash
docker compose -f 06_production_backend_simulation/docker-compose.yml up --build
```

---
**Reading Sequence:** [← 05 Django Under the Hood](../05_django_under_the_hood/README.md) | [Index](../README.md) | [Full Checklist (`TODO.md`) →](../TODO.md)
