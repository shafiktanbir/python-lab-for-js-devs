from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

from httpx import ASGITransport, AsyncClient

SIM_DIR = Path(__file__).resolve().parent.parent / "06_production_backend_simulation"
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))


async def test_fastapi_sqlalchemy_pydantic_and_worker_flow(tmp_path: Path) -> None:
    app_mod = importlib.import_module("sim_api.app")
    queue_mod = importlib.import_module("sim_api.queue")
    db_mod = importlib.import_module("sim_api.database")

    queue = queue_mod.InMemoryJobQueue()
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'test_sim.db'}"
    app = app_mod.create_app(database_url=db_url, job_queue=queue)

    # Manually initialize schema for ASGITransport (lifespan doesn't auto-run on bare ASGITransport)
    engine, _ = db_mod.create_db(db_url)
    await db_mod.init_models(engine)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Health + custom timing middleware header
        health = await client.get("/health")
        assert health.status_code == 200
        assert "X-Process-Time-Ms" in health.headers

        # 2. Pydantic v2 rejects invalid negative price (422)
        bad = await client.post(
            "/items",
            json={"sku": "kb-01", "name": "Bad", "price": "-5.00", "stock": 1},
        )
        assert bad.status_code == 422

        # 3. Create item (SKU normalized to uppercase by Pydantic validator)
        created = await client.post(
            "/items",
            json={"sku": " kb-01 ", "name": "Mechanical Keyboard", "price": "129.99", "stock": 5},
        )
        assert created.status_code == 201
        assert created.json()["sku"] == "KB-01"
        assert created.json()["price"] == "129.99"

        # 4. Duplicate SKU returns 409 Conflict
        dup = await client.post(
            "/items",
            json={"sku": "KB-01", "name": "Dup", "price": "10.00", "stock": 1},
        )
        assert dup.status_code == 409

        # 5. Place order -> decrements stock + enqueues background job (202 Accepted)
        order = await client.post("/orders", json={"sku": "kb-01", "quantity": 2})
        assert order.status_code == 202
        body = order.json()
        assert body["status"] == "queued"
        assert body["job_id"].startswith("job-")

        # 6. Verify stock decremented in async SQLAlchemy DB
        items = (await client.get("/items")).json()
        assert items[0]["stock"] == 3

        # 6b. Overselling returns 409 and leaves stock untouched; missing SKU returns 404
        oversell = await client.post("/orders", json={"sku": "kb-01", "quantity": 10})
        assert oversell.status_code == 409
        missing = await client.post("/orders", json={"sku": "no-such-sku", "quantity": 1})
        assert missing.status_code == 404
        assert (await client.get("/items")).json()[0]["stock"] == 3

    # 7. Background worker consumes and executes the queued job
    fulfilled: list[dict[str, Any]] = []

    async def handle_fulfill(payload: dict[str, Any]) -> str:
        fulfilled.append(payload)
        return f"fulfilled:{payload['order_id']}"

    result = await queue_mod.process_one_job(queue, {"fulfill_order": handle_fulfill})
    assert result is not None and result.startswith("fulfilled:ord-")
    assert fulfilled[0]["sku"] == "KB-01"
    assert fulfilled[0]["quantity"] == 2
    await engine.dispose()
