"""Typed helpers for consuming and cleaning RabbitMQ queues in tests."""

from __future__ import annotations

import json
import time
from typing import Any

import pika
from pika.adapters.blocking_connection import BlockingChannel, BlockingConnection
from pika.spec import Basic, BasicProperties

from framework.config import Settings


def connect(settings: Settings) -> BlockingConnection:
    return pika.BlockingConnection(
        pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port,
            credentials=pika.PlainCredentials(
                settings.rabbitmq_user,
                settings.rabbitmq_password.get_secret_value(),
            ),
        )
    )


def purge_queue(conn: BlockingConnection, queue_name: str) -> int:
    channel = conn.channel()
    try:
        channel.queue_declare(queue=queue_name, durable=True)
        result = channel.queue_purge(queue=queue_name)
        return result.method.message_count or 0
    finally:
        channel.close()


def consume_one(conn: BlockingConnection, queue_name: str, timeout_s: float = 10.0) -> dict[str, Any] | None:
    channel = conn.channel()
    received: list[dict[str, Any]] = []

    def _on_message(ch: BlockingChannel, method: Basic.Deliver, properties: BasicProperties, body: bytes) -> None:
        payload: dict[str, Any] = json.loads(body)
        tag = method.delivery_tag
        if tag is None:
            raise RuntimeError("Consumed message without delivery tag")
        ch.basic_ack(delivery_tag=tag)
        received.append(payload)

    try:
        channel.queue_declare(queue=queue_name, durable=True)
        tag = channel.basic_consume(queue=queue_name, on_message_callback=_on_message)
        deadline = time.monotonic() + timeout_s
        while not received and time.monotonic() < deadline:
            conn.process_data_events(time_limit=0.5)
        channel.basic_cancel(tag)
    finally:
        channel.close()
    return received[0] if received else None
