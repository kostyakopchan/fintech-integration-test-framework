# FinTech Integration Test Framework

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-9.2-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-1.66-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-3.13-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI/CD-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)
![Allure](https://img.shields.io/badge/Allure-Reports-E0234E?style=for-the-badge&logo=allure&logoColor=white)
![Stripe](https://img.shields.io/badge/Stripe-Test_Mode-635BFF?style=for-the-badge&logo=stripe&logoColor=white)
![mypy](https://img.shields.io/badge/mypy-strict-2A6DB2?style=for-the-badge&logo=python&logoColor=white)

Hybrid integration and E2E test framework for a payment processing service:
real Stripe Test Mode API + local webhook-processing microservice
(PostgreSQL, RabbitMQ) + public UI demo stand.

Built to demonstrate Middle+ QA Automation skills: typed contracts,
infrastructure-as-code, CI/CD with reporting, and test isolation across
API / UI / DB / message queue layers.

## Stack

- **Language**: Python 3.11+, strict mypy typing
- **Test runner**: pytest with markers (`api`, `ui`, `db`, `mq`, `smoke`)
- **API client**: requests + pydantic schemas (forward-compatible via `extra="allow"`)
- **UI automation**: Playwright with Page Object Model
- **Database**: psycopg2, parameterized queries, autouse cleanup fixtures
- **Message queue**: pika BlockingConnection with heartbeat-aware consumer
- **Infrastructure**: Docker Compose (PostgreSQL 16, RabbitMQ 3.13, custom SUT)
- **CI/CD**: GitHub Actions with Allure reporting on GitHub Pages
- **Quality gates**: black, flake8, mypy strict

## Architecture

```text
Stripe Test Mode --HTTPS--> payment-webhook-stub (SUT, Docker)
                                |            |
                                |            +--> PostgreSQL (payments)
                                |
                                +--> RabbitMQ (payment_events, durable)

Test framework (pytest) ---> Stripe API   : -m api
                         ---> SauceDemo UI: -m ui (Playwright + POM)
                         ---> SUT webhook : -m db  (PostgreSQL state)
                         ---> RabbitMQ    : -m mq  (event publication)
```

**Test layers:**

1. **API tests** (`-m api`): real HTTP to Stripe Test Mode, test cards (`pm_card_visa`, `pm_card_chargeDeclined`), contract validation via pydantic
2. **UI tests** (`-m ui`): Playwright + Page Object Model on SauceDemo, retrying assertions via `expect`
3. **DB tests** (`-m db`): hybrid path Stripe → SUT webhook → PostgreSQL state, idempotency checks
4. **MQ tests** (`-m mq`): event publication, ack-after-parse consumer, queue isolation via autouse fixtures
5. **Smoke test**: framework bootstrap validation

## Quick Start

### Prerequisites

- Python 3.11+
- Poetry 2.x
- Docker with Compose v2

### Installation

```bash
poetry install
poetry run playwright install chromium
docker compose up -d
```

### Configuration

```bash
cp .env.example .env
# edit .env: put your Stripe test key (sk_test_...) into QA_STRIPE_SECRET_KEY
# for CI: add the same key as repository secret QA_STRIPE_SECRET_KEY
```

### Run tests

```bash
poetry run pytest -q            # all suites
poetry run pytest -q -m api     # single suite: api | ui | db | mq
```

### Quality gates

```bash
poetry run black --check .
poetry run flake8 .
poetry run mypy .
```

## CI/CD and reporting

Every push/PR to `main` runs: compose infrastructure → health wait →
Playwright browsers → lint/type gates → pytest with Allure results →
report publish → teardown. Report and teardown run even on red builds
(`if: always()`).

**Live Allure report**: https://kostyakopchan.github.io/fintech-integration-test-framework/

## Project structure

```text
.github/workflows/ci.yml   # GitHub Actions: gates + tests + Allure
docker-compose.yaml        # postgres + rabbitmq + sut
framework/
  api/                     # StripeClient, SutClient, pydantic schemas
  db/                      # PostgreSQL state helpers
  mq/                      # RabbitMQ consume/purge helpers
  ui/pages/                # Playwright Page Objects
  config.py                # typed settings (pydantic-settings, QA_* env)
  wait.py                  # bounded polling instead of blind sleeps
sut/                       # payment-webhook-stub: provided SUT, not modified
tests/
  api/ ui/ db/ mq/         # suites by layer
  conftest.py              # shared fixtures (clients, pg connection)
docs/knowledge_check.md    # mentoring register: design-defense questions
```

## Key design decisions

- Per-request timeouts from config, not hardcoded: CI and local networks differ
- `extra="allow"` in response schemas: forward compatibility with Stripe API evolution
- `wait_for_url` inside Page Objects: navigation commit is explicit, no DOM races
- Retrying `expect(...)` assertions instead of one-shot reads in UI tests
- autouse cleanup fixtures (DB truncate, queue purge): test isolation by design
- Bounded `wait_for` polling instead of `time.sleep`: deadlines, not guesses
- BlockingConnection + `process_data_events` loop on pinned pika 1.5.1: heartbeats handled, deprecation acknowledged and suppressed explicitly, migration deferred consciously
- SUT excluded from project linters: provided code is not framework code

## Author

**Konstantin Kopchan**

- GitHub: [@kostyakopchan](https://github.com/kostyakopchan)
- LinkedIn: [Konstantin Kopchan](https://www.linkedin.com/in/konstantin-kopchan/)
- Telegram: @k_kopchan
