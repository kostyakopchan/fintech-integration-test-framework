"""payment-webhook-stub: ready-made SUT for integration tests.

Receives Stripe-like webhooks, persists them to PostgreSQL and publishes
an event to RabbitMQ. Provided by mentor; do not modify business logic.
"""

from __future__ import annotations

import json
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pika
import psycopg2

QUEUE_NAME = os.getenv("QUEUE_NAME", "payment_events")


def _pg_connect() -> psycopg2.extensions.connection:
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "qa_db"),
        user=os.getenv("POSTGRES_USER", "qa_user"),
        password=os.getenv("POSTGRES_PASSWORD", "qa_password"),
    )


def _mq_params() -> pika.ConnectionParameters:
    return pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        port=int(os.getenv("RABBITMQ_PORT", "5672")),
        credentials=pika.PlainCredentials(
            os.getenv("RABBITMQ_USER", "qa_user"),
            os.getenv("RABBITMQ_PASSWORD", "qa_password"),
        ),
        heartbeat=0,
    )


def _init_schema() -> None:
    conn = _pg_connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS payments (
                    id SERIAL PRIMARY KEY,
                    event_id TEXT UNIQUE NOT NULL,
                    event_type TEXT NOT NULL,
                    payload JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
                )
                """
            )
        conn.commit()
    finally:
        conn.close()


def _declare_queue() -> None:
    conn = pika.BlockingConnection(_mq_params())
    try:
        conn.channel().queue_declare(queue=QUEUE_NAME, durable=True)
    finally:
        conn.close()


def _persist(event: dict[str, Any], event_id: str, event_type: str) -> None:
    conn = _pg_connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO payments (event_id, event_type, payload) VALUES (%s, %s, %s) "
                "ON CONFLICT (event_id) DO NOTHING",
                (event_id, event_type, json.dumps(event)),
            )
        conn.commit()
    finally:
        conn.close()


def _publish(event: dict[str, Any]) -> None:
    conn = pika.BlockingConnection(_mq_params())
    try:
        channel = conn.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(event).encode(),
            properties=pika.BasicProperties(delivery_mode=2, content_type="application/json"),
        )
    finally:
        conn.close()


class StubHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "ok"})
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/stripe/webhook":
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            event: dict[str, Any] = json.loads(raw)
            event_id = str(event.get("id", "evt_unknown"))
            event_type = str(event.get("type", "unknown"))
            _persist(event, event_id, event_type)
            _publish(event)
        except Exception as exc:
            traceback.print_exc()
            self._send_json(500, {"error": str(exc)})
            return
        self._send_json(200, {"received": True, "event_id": event_id})


def main() -> None:
    _init_schema()
    _declare_queue()
    port = int(os.getenv("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), StubHandler).serve_forever()


if __name__ == "__main__":
    main()
