"""Typed framework configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Framework settings. Override any value via QA_* environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="QA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    stripe_secret_key: SecretStr = SecretStr("sk_test_replace_me")
    stripe_api_url: str = "https://api.stripe.com/v1"
    api_timeout_s: float = 10.0
    sut_base_url: str = "http://localhost:8080"

    ui_base_url: str = "https://www.saucedemo.com"
    ui_headless: bool = True
    ui_timeout_ms: int = 10_000
    ui_username: str = "standard_user"
    ui_password: SecretStr = SecretStr("secret_sauce")

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "qa_db"
    postgres_user: str = "qa_user"
    postgres_password: SecretStr = SecretStr("qa_password")

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_user: str = "qa_user"
    rabbitmq_password: SecretStr = SecretStr("qa_password")

    mq_queue_name: str = "payment_events"
    mq_consume_timeout_s: float = 10.0


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings instance."""
    return Settings()
