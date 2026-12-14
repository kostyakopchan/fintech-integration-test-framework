"""Smoke tests: verify that the framework bootstrap is wired correctly."""

import pytest

from framework.config import get_settings


@pytest.mark.smoke
def test_settings_are_loaded_and_cached() -> None:
    settings = get_settings()
    assert settings.stripe_api_url.startswith("https://")
    assert settings.postgres_port > 0
    assert get_settings() is settings
