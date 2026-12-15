"""Database fixtures: connection per test and autouse cleanup of payments."""

from __future__ import annotations

from collections.abc import Iterator

import psycopg2
import pytest
from psycopg2.extensions import connection as PgConnection

from framework.config import get_settings
from framework.db.postgres import truncate_payments


@pytest.fixture()
def pg_connection() -> Iterator[PgConnection]:
    settings = get_settings()
    conn = psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
    )
    yield conn
    conn.close()


@pytest.fixture(autouse=True)
def clean_payments(pg_connection: PgConnection) -> Iterator[None]:
    truncate_payments(pg_connection)
    yield
    truncate_payments(pg_connection)
