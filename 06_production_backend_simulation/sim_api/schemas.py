"""Pydantic v2 schemas (Python's equivalent to Zod + TypeScript interfaces)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ItemCreate(BaseModel):
    sku: str = Field(min_length=3, max_length=32, examples=["KB-MECH-01"])
    name: str = Field(min_length=1, max_length=120)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0, default=0)

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value: str) -> str:
        return value.strip().upper()


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    price: Decimal
    stock: int
    created_at: datetime


class OrderCreate(BaseModel):
    sku: str = Field(min_length=3, max_length=32)
    quantity: int = Field(gt=0, le=100)


class OrderAccepted(BaseModel):
    order_id: str
    sku: str
    quantity: int
    job_id: str
    status: str = "queued"
