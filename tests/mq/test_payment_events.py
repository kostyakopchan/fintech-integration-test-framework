"""Async checks: SUT publishes payment events to RabbitMQ."""

from __future__ import annotations

from typing import Any

import pytest
from pika.adapters.blocking_connection import BlockingConnection
from psycopg2.extensions import connection as PgConnection

from framework.api.schemas import StripeEvent
from framework.api.stripe_client import StripeClient
from framework.api.sut_client import SutClient
from framework.config import get_settings
from framework.db.postgres import fetch_payment
from framework.mq.rabbit import consume_one
from framework.wait import wait_for

pytestmark = pytest.mark.mq


def test_successful_payment_publishes_event(
    stripe_client: StripeClient,
    sut_client: SutClient,
    rabbit_connection: BlockingConnection,
) -> None:
    settings = get_settings()
    intent = stripe_client.create_payment_intent(amount=1900, currency="usd", payment_method="pm_card_visa")

    def _event_visible() -> bool:
        events = stripe_client.list_events("payment_intent.succeeded")
        return any(e.data.object.get("id") == intent.id for e in events)

    wait_for(_event_visible)
    events = stripe_client.list_events("payment_intent.succeeded")
    event = next(e for e in events if e.data.object.get("id") == intent.id)
    sut_client.post_webhook(event.model_dump())

    message = consume_one(rabbit_connection, settings.mq_queue_name, settings.mq_consume_timeout_s)
    assert message is not None
    published = StripeEvent.model_validate(message)
    assert published.id == event.id
    assert published.type == "payment_intent.succeeded"
    assert published.data.object["id"] == intent.id


def test_queue_is_empty_without_webhook(rabbit_connection: BlockingConnection) -> None:
    settings = get_settings()
    message = consume_one(rabbit_connection, settings.mq_queue_name, timeout_s=2.0)
    assert message is None


def test_published_payload_matches_db_row(
    sut_client: SutClient, rabbit_connection: BlockingConnection, pg_connection: PgConnection
) -> None:
    settings = get_settings()
    event: dict[str, Any] = {
        "id": "evt_mq_db_1",
        "type": "payment_intent.succeeded",
        "data": {"object": {"id": "pi_mq_db_1"}},
    }
    sut_client.post_webhook(event)
    message = consume_one(rabbit_connection, settings.mq_queue_name, settings.mq_consume_timeout_s)
    assert message is not None
    row = fetch_payment(pg_connection, event["id"])
    assert row is not None
    assert row["payload"] == message
