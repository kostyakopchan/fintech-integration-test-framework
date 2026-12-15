"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import Iterator

import psycopg2
import pytest
from psycopg2.extensions import connection as PgConnection

from framework.api.stripe_client import StripeClient
from framework.config import get_settings

from framework.api.sut_client import SutClient


@pytest.fixture(scope="session")
def stripe_client() -> Iterator[StripeClient]:
    settings = get_settings()
    key = settings.stripe_secret_key.get_secret_value()
    if not key.startswith("sk_test_"):
        pytest.skip("QA_STRIPE_SECRET_KEY is not set to a Stripe test key")
    client = StripeClient(settings)
    yield client
    client.close()


@pytest.fixture(scope="session")
def sut_client() -> Iterator[SutClient]:
    client = SutClient(get_settings())
    yield client
    client.close()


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
