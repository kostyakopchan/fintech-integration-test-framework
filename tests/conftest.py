"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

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
