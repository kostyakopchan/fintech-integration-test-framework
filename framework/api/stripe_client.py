"""Typed HTTP client for the Stripe Test Mode API."""

from __future__ import annotations

from typing import Any

import requests

from framework.api.schemas import PaymentIntent, StripeErrorEnvelope, StripeEvent
from framework.config import Settings


class StripeAPIError(Exception):
    """Raised when Stripe returns a non-2xx response."""

    def __init__(self, status_code: int, payload: dict[str, Any]) -> None:
        super().__init__(f"Stripe API error {status_code}: {payload}")
        self.status_code = status_code
        self.payload = payload
        self.error = StripeErrorEnvelope.model_validate(payload).error


class StripeClient:
    """Minimal Stripe client: enough for payment-intent integration tests."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.stripe_api_url.rstrip("/")
        self._timeout = settings.api_timeout_s
        self._session = requests.Session()
        self._session.headers.update({"Authorization": f"Bearer {settings.stripe_secret_key.get_secret_value()}"})

    def _request(
        self,
        method: str,
        path: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        response = self._session.request(
            method, f"{self._base_url}{path}", data=data, params=params, timeout=self._timeout
        )
        payload: dict[str, Any] = response.json()
        if response.status_code >= 400:
            raise StripeAPIError(response.status_code, payload)
        return payload

    def create_payment_intent(
        self, amount: int, currency: str, payment_method: str, confirm: bool = True
    ) -> PaymentIntent:
        payload = self._request(
            "POST",
            "/payment_intents",
            data={
                "amount": amount,
                "currency": currency,
                "payment_method": payment_method,
                "confirm": str(confirm).lower(),
                "automatic_payment_methods[enabled]": "true",
                "automatic_payment_methods[allow_redirects]": "never",
            },
        )
        return PaymentIntent.model_validate(payload)

    def retrieve_payment_intent(self, payment_intent_id: str) -> PaymentIntent:
        payload = self._request("GET", f"/payment_intents/{payment_intent_id}")
        return PaymentIntent.model_validate(payload)

    def retrieve_event(self, event_id: str) -> StripeEvent:
        payload = self._request("GET", f"/events/{event_id}")
        return StripeEvent.model_validate(payload)

    def list_events(self, event_type: str, limit: int = 20) -> list[StripeEvent]:
        payload = self._request("GET", "/events", params={"type": event_type, "limit": limit})
        return [StripeEvent.model_validate(item) for item in payload["data"]]

    def close(self) -> None:
        self._session.close()
