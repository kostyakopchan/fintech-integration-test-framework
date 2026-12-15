"""Hybrid integration tests: Stripe -> SUT webhook -> PostgreSQL state."""

from __future__ import annotations

import pytest
from psycopg2.extensions import connection as PgConnection

from framework.api.stripe_client import StripeClient
from framework.api.sut_client import SutClient
from framework.db.postgres import count_payments, fetch_payment
from framework.wait import wait_for

pytestmark = pytest.mark.db


def test_table_is_clean_at_test_start(pg_connection: PgConnection) -> None:
    assert count_payments(pg_connection) == 0


def test_webhook_persists_stripe_event(
    stripe_client: StripeClient, sut_client: SutClient, pg_connection: PgConnection
) -> None:
    intent = stripe_client.create_payment_intent(amount=1500, currency="usd", payment_method="pm_card_visa")

    def _event_visible() -> bool:
        events = stripe_client.list_events("payment_intent.succeeded")
        return any(e.data.object.get("id") == intent.id for e in events)

    wait_for(_event_visible)
    events = stripe_client.list_events("payment_intent.succeeded")
    event = next(e for e in events if e.data.object.get("id") == intent.id)
    sut_client.post_webhook(event.model_dump())

    row = fetch_payment(pg_connection, event.id)
    assert row is not None
    assert row["event_type"] == "payment_intent.succeeded"
    assert row["payload"]["data"]["object"]["id"] == intent.id


def test_duplicate_webhook_does_not_duplicate_row(sut_client: SutClient, pg_connection: PgConnection) -> None:
    event = {"id": "evt_dup_1", "type": "payment_intent.succeeded", "data": {"object": {"id": "pi_dup_1"}}}
    sut_client.post_webhook(event)
    sut_client.post_webhook(event)
    assert count_payments(pg_connection) == 1
