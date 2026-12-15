"""Integration tests against Stripe Test Mode (real HTTP, test cards)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from framework.api.schemas import PaymentIntent
from framework.api.stripe_client import StripeAPIError, StripeClient

pytestmark = pytest.mark.api


def test_payment_intent_succeeds_with_visa_test_card(stripe_client: StripeClient) -> None:
    intent = stripe_client.create_payment_intent(amount=1000, currency="usd", payment_method="pm_card_visa")
    assert intent.status == "succeeded"
    assert intent.amount == 1000
    assert intent.currency == "usd"
    assert intent.id.startswith("pi_")


def test_declined_card_returns_card_declined_error(stripe_client: StripeClient) -> None:
    with pytest.raises(StripeAPIError) as exc_info:
        stripe_client.create_payment_intent(amount=1000, currency="usd", payment_method="pm_card_chargeDeclined")
    assert exc_info.value.status_code == 402
    assert exc_info.value.error.code == "card_declined"


def test_retrieved_intent_matches_created_one(stripe_client: StripeClient) -> None:
    created = stripe_client.create_payment_intent(amount=2500, currency="eur", payment_method="pm_card_visa")
    fetched = stripe_client.retrieve_payment_intent(created.id)
    assert fetched.id == created.id
    assert fetched.amount == created.amount
    assert fetched.status == created.status


def test_schema_rejects_payload_without_required_fields() -> None:
    with pytest.raises(ValidationError):
        PaymentIntent.model_validate({"id": "pi_missing_fields", "object": "payment_intent"})
