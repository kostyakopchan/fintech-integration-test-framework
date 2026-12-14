# FinTech Integration Test Framework

Integration and E2E test framework for a payment processing service:
external Stripe Test Mode API + local webhook-processing microservice
(PostgreSQL, RabbitMQ) + public UI demo stand.

## Stack

Python 3.11+, pytest, Playwright, requests, pydantic, psycopg2, pika,
Docker, docker-compose, GitHub Actions, Allure.

## SUT

`payment-webhook-stub` — ready-made test stub, see `sut/README.md`.

## Requirements

- Python 3.11+
- Poetry 2.x
- Docker (from task 2)

## Setup

    poetry install

## Quality gates

    poetry run black --check .
    poetry run flake8 .
    poetry run mypy .
    poetry run pytest -q

## Project structure

    framework/   # test framework code (config, clients, helpers)
    tests/       # api / ui / db / mq test suites
    sut/         # system under test reference