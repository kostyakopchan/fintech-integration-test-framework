"""Pydantic schemas for Stripe API responses (contract validation)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class PaymentIntent(BaseModel):
    """Subset of the Stripe PaymentIntent contract asserted by tests."""

    model_config = ConfigDict(extra="allow")

    id: str
    object: Literal["payment_intent"]
    amount: int
    currency: str
    status: str
    created: int
    client_secret: str | None = None
    payment_method: str | None = None


class EventData(BaseModel):
    model_config = ConfigDict(extra="allow")

    object: dict[str, Any]


class StripeEvent(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    object: Literal["event"]
    type: str
    data: EventData


class StripeError(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str
    code: str | None = None
    message: str | None = None


class StripeErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="allow")

    error: StripeError
