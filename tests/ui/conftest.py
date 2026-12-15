"""Playwright fixtures: session browser, per-test context and page."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser, Page, sync_playwright

from framework.config import get_settings


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    settings = get_settings()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=settings.ui_headless)
        yield browser
        browser.close()


@pytest.fixture()
def page(browser: Browser) -> Iterator[Page]:
    settings = get_settings()
    context = browser.new_context(base_url=settings.ui_base_url)
    context.set_default_timeout(settings.ui_timeout_ms)
    page = context.new_page()
    yield page
    context.close()
