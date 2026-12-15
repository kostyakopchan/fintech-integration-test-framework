# SUT: payment-webhook-stub

Готовая тестовая заглушка микросервиса-обработчика вебхуков.
Предоставляется ментором, бизнес-логику не модифицируем.
Будет контейнеризована в задаче 2 (docker-compose: PostgreSQL + RabbitMQ + SUT).

Эндпоинты:
- GET /health -> {"status": "ok"}
- POST /stripe/webhook -> {"received": true}

Исходник будущего `sut/app.py` — скрипт `payment-webhook-stub`
из сообщения ментора (задача 1), вставляется без изменений.

```python
# payment-webhook-stub
# Готовая тестовая заглушка. Не является бизнес-логикой, которую нужно развивать.
# Используется как SUT для интеграционных тестов.

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class StubHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict[str, object]) -> None:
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
        if self.path == "/stripe/webhook":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else ""
            print(f"[payment-webhook-stub] received webhook: {raw[:1000]}", flush=True)
            self._send_json(200, {"received": True})
        else:
            self._send_json(404, {"error": "not found"})


def main() -> None:
    port = int(os.getenv("PORT", "8080"))
    HTTPServer(("0.0.0.0", port), StubHandler).serve_forever()


if __name__ == "__main__":
    main()
```

## Поведение заглушки (версия для задачи 2)

- POST /stripe/webhook: пишет событие в таблицу `payments`
  (event_id UNIQUE, event_type, payload JSONB, created_at),
  публикует то же событие в durable-очередь `payment_events`
  (delivery_mode=2). Повторный event_id не дублирует строку (ON CONFLICT DO NOTHING).
- GET /health: liveness-проба.
- Таблица создается при старте (CREATE TABLE IF NOT EXISTS).

## Переменные окружения SUT

PORT, POSTGRES_HOST/PORT/DB/USER/PASSWORD, RABBITMQ_HOST/PORT/USER/PASSWORD, QUEUE_NAME.