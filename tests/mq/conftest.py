"""RabbitMQ fixtures: connection per test and autouse queue/db cleanup."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from pika.adapters.blocking_connection import BlockingConnection
from psycopg2.extensions import connection as PgConnection

from framework.config import get_settings
from framework.db.postgres import truncate_payments
from framework.mq.rabbit import connect, purge_queue


@pytest.fixture()
def rabbit_connection() -> Iterator[BlockingConnection]:
    conn = connect(get_settings())
    yield conn
    conn.close()


@pytest.fixture(autouse=True)
def clean_mq_state(rabbit_connection: BlockingConnection, pg_connection: PgConnection) -> Iterator[None]:
    settings = get_settings()
    purge_queue(rabbit_connection, settings.mq_queue_name)
    truncate_payments(pg_connection)
    yield
    purge_queue(rabbit_connection, settings.mq_queue_name)
    truncate_payments(pg_connection)
