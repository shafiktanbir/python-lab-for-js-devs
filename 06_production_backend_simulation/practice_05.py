"""Practice Kata 05 — Production Backend Simulation (Pydantic v2 + Idempotency + Async Queue).

Run `make practice-05` (or `python 06_production_backend_simulation/practice_05.py`).
Each exercise is checked independently — turn every [TODO] into [PASS]!
"""

from __future__ import annotations

import asyncio
import sys
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, ValidationError, field_validator


class PaymentIntentRequest(BaseModel):
    """Pydantic v2 schema:
    - `amount` must be > 0 (Decimal)
    - `currency` must be stripped, uppercased, and exactly 3 ASCII letters (e.g. 'usd' -> 'USD')
    """

    amount: Decimal = Field(gt=0)
    currency: str

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        raise NotImplementedError("TODO: Strip, uppercase, and enforce 3 alphabetic chars")


class IdempotentPaymentService:
    """In-memory simulation of an idempotent payment API + async webhook queue."""

    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = {}
        self.queued_events: list[dict[str, Any]] = []

    async def charge(self, idempotency_key: str, req: PaymentIntentRequest) -> dict[str, Any]:
        """If `idempotency_key` was already processed, return the cached receipt WITHOUT
        enqueueing a duplicate webhook event. Otherwise store the receipt, append a
        `{"event": "payment.succeeded", "key": idempotency_key, "amount": str(req.amount)}`
        dict to `self.queued_events`, and return the receipt.
        """
        raise NotImplementedError("TODO: Implement idempotent charge + single event enqueue")


def _check_pydantic_validator() -> None:
    req = PaymentIntentRequest(amount=Decimal("49.99"), currency=" usd ")
    assert req.currency == "USD"
    try:
        PaymentIntentRequest(amount=Decimal("10.00"), currency="US1")
        raise AssertionError("Expected ValidationError for non-alpha currency")
    except ValidationError:
        pass


async def _check_idempotent_charge() -> None:
    svc = IdempotentPaymentService()
    req = PaymentIntentRequest(amount=Decimal("25.00"), currency="usd")
    first = await svc.charge("idem-123", req)
    second = await svc.charge("idem-123", req)
    assert first == second
    assert len(svc.queued_events) == 1, f"Duplicate event enqueued: {len(svc.queued_events)}"


async def _run_checks() -> None:
    checks: list[tuple[str, Any, bool]] = [
        ("PaymentIntentRequest (Pydantic v2 validator)", _check_pydantic_validator, False),
        ("IdempotentPaymentService (dedupe + queue)", _check_idempotent_charge, True),
    ]
    passed = 0
    for name, fn, is_async in checks:
        try:
            if is_async:
                await fn()
            else:
                fn()
            print(f"  [PASS] {name}")
            passed += 1
        except NotImplementedError as err:
            print(f"  [TODO] {name} — {err}")
        except AssertionError as err:
            print(f"  [FAIL] {name} — {err}")
    print(f"\nScore: {passed}/{len(checks)} solved")
    sys.exit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    asyncio.run(_run_checks())
