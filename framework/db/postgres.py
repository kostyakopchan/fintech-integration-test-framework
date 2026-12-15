"""Typed helpers for asserting PostgreSQL state in integration tests."""

from __future__ import annotations

from typing import Any

from psycopg2.extensions import connection as PgConnection


def truncate_payments(conn: PgConnection) -> None:
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE payments RESTART IDENTITY")
    conn.commit()


def count_payments(conn: PgConnection) -> int:
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM payments")
        row = cur.fetchone()
    return int(row[0])


def fetch_payment(conn: PgConnection, event_id: str) -> dict[str, Any] | None:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT event_id, event_type, payload, created_at FROM payments WHERE event_id = %s",
            (event_id,),
        )
        row = cur.fetchone()
    if row is None:
        return None
    return {"event_id": row[0], "event_type": row[1], "payload": row[2], "created_at": row[3]}
