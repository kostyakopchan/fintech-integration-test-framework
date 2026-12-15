"""Typed HTTP client for the local webhook-processing SUT."""

from __future__ import annotations

from typing import Any

import requests

from framework.config import Settings


class SutClient:
    """Client for payment-webhook-stub running in docker-compose."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.sut_base_url.rstrip("/")
        self._timeout = settings.api_timeout_s
        self._session = requests.Session()

    def health(self) -> dict[str, Any]:
        response = self._session.get(f"{self._base_url}/health", timeout=self._timeout)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        return payload

    def post_webhook(self, event: dict[str, Any]) -> dict[str, Any]:
        response = self._session.post(f"{self._base_url}/stripe/webhook", json=event, timeout=self._timeout)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        return payload

    def close(self) -> None:
        self._session.close()
