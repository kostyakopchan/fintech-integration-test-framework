"""Database fixtures: connection per test and autouse cleanup of payments."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from psycopg2.extensions import connection as PgConnection

from framework.db.postgres import truncate_payments


@pytest.fixture(autouse=True)
def clean_payments(pg_connection: PgConnection) -> Iterator[None]:
    truncate_payments(pg_connection)
    yield
    truncate_payments(pg_connection)
