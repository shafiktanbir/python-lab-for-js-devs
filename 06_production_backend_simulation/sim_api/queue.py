"""Async Background Job Queue & Worker (BullMQ / ARQ pattern with InMemory & Redis backends)."""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import asdict, dataclass
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class Job:
    job_id: str
    task_name: str
    payload: dict[str, Any]


class JobQueue(Protocol):
    async def enqueue(self, task_name: str, payload: dict[str, Any]) -> Job: ...
    async def dequeue(self, timeout_s: float = 0.1) -> Job | None: ...


class InMemoryJobQueue:
    """Zero-dependency async queue for instant local simulation and pytest runs."""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[Job] = asyncio.Queue()

    async def enqueue(self, task_name: str, payload: dict[str, Any]) -> Job:
        job = Job(job_id=f"job-{uuid.uuid4().hex[:8]}", task_name=task_name, payload=payload)
        await self._queue.put(job)
        return job

    async def dequeue(self, timeout_s: float = 0.1) -> Job | None:
        try:
            return await asyncio.wait_for(self._queue.get(), timeout=timeout_s)
        except TimeoutError:
            return None


class RedisJobQueue:
    """Production Redis List queue (`LPUSH` / `BRPOP`) using `redis.asyncio`."""

    def __init__(self, redis_url: str, key: str = "py_lab:jobs") -> None:
        import redis.asyncio as aioredis

        self._client = aioredis.from_url(redis_url, decode_responses=True)
        self._key = key

    async def enqueue(self, task_name: str, payload: dict[str, Any]) -> Job:
        job = Job(job_id=f"job-{uuid.uuid4().hex[:8]}", task_name=task_name, payload=payload)
        await self._client.lpush(self._key, json.dumps(asdict(job)))  # type: ignore[misc]
        return job

    async def dequeue(self, timeout_s: float = 1.0) -> Job | None:
        result = await self._client.brpop([self._key], timeout=max(1, int(timeout_s)))  # type: ignore[misc]
        if not result:
            return None
        _, raw = result
        data = json.loads(raw)
        return Job(job_id=data["job_id"], task_name=data["task_name"], payload=data["payload"])


async def process_one_job(
    queue: JobQueue,
    handlers: dict[str, Callable[[dict[str, Any]], Awaitable[str]]],
) -> str | None:
    """Worker tick: pop one job and dispatch to its async handler."""
    job = await queue.dequeue(timeout_s=0.05)
    if job is None:
        return None
    handler = handlers.get(job.task_name)
    if handler is None:
        raise KeyError(f"No handler registered for task {job.task_name!r}")
    return await handler(job.payload)
