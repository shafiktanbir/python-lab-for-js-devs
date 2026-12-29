"""FastAPI ASGI Application Factory (Express/NestJS equivalent with DI, Pydantic v2, Async SQLAlchemy)."""

from __future__ import annotations

import os
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from .database import Item, create_db, init_models
from .queue import InMemoryJobQueue, JobQueue, RedisJobQueue
from .schemas import ItemCreate, ItemOut, OrderAccepted, OrderCreate


def create_app(
    database_url: str | None = None,
    job_queue: JobQueue | None = None,
) -> FastAPI:
    engine, session_factory = create_db(database_url)
    redis_url = os.getenv("REDIS_URL")
    queue: JobQueue = job_queue or (
        RedisJobQueue(redis_url) if redis_url else InMemoryJobQueue()
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        await init_models(engine)
        yield
        await engine.dispose()

    app = FastAPI(title="PyLab Production Backend Simulation", version="0.3.0", lifespan=lifespan)
    app.state.job_queue = queue
    app.state.session_factory = session_factory

    @app.middleware("http")
    async def add_timing_header(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Process-Time-Ms"] = f"{(time.perf_counter() - start) * 1000:.2f}"
        return response

    async def get_db() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
    async def create_item(
        payload: ItemCreate,
        db: AsyncSession = Depends(get_db),  # noqa: B008
    ) -> Item:
        item = Item(
            sku=payload.sku,
            name=payload.name,
            price=payload.price,
            stock=payload.stock,
        )
        db.add(item)
        try:
            await db.commit()
        except IntegrityError as exc:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"SKU {payload.sku!r} already exists.",
            ) from exc
        await db.refresh(item)
        return item

    @app.get("/items", response_model=list[ItemOut])
    async def list_items(db: AsyncSession = Depends(get_db)) -> list[Item]:  # noqa: B008
        result = await db.execute(select(Item).order_by(Item.id))
        return list(result.scalars().all())

    @app.post("/orders", response_model=OrderAccepted, status_code=status.HTTP_202_ACCEPTED)
    async def place_order(
        payload: OrderCreate,
        db: AsyncSession = Depends(get_db),  # noqa: B008
    ) -> OrderAccepted:
        sku = payload.sku.strip().upper()
        # Atomic conditional UPDATE prevents overselling under concurrent requests
        stmt = (
            update(Item)
            .where(Item.sku == sku, Item.stock >= payload.quantity)
            .values(stock=Item.stock - payload.quantity)
            .returning(Item.id)
        )
        updated_id = await db.scalar(stmt)
        if updated_id is None:
            exists = await db.scalar(select(Item.id).where(Item.sku == sku))
            if exists is None:
                raise HTTPException(status_code=404, detail=f"SKU {sku!r} not found.")
            raise HTTPException(status_code=409, detail="Insufficient stock.")

        await db.commit()

        order_id = f"ord-{uuid.uuid4().hex[:8]}"
        job = await queue.enqueue(
            "fulfill_order",
            {"order_id": order_id, "sku": sku, "quantity": payload.quantity},
        )
        return OrderAccepted(order_id=order_id, sku=sku, quantity=payload.quantity, job_id=job.job_id)

    return app


app = create_app()
