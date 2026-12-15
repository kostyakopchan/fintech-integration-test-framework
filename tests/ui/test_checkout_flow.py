"""UI tests: user path up to payment completion on the public demo stand."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from framework.config import get_settings
from framework.ui.pages.inventory_page import InventoryPage
from framework.ui.pages.login_page import LoginPage

pytestmark = pytest.mark.ui


def _login(page: Page, username: str) -> InventoryPage:
    settings = get_settings()
    login = LoginPage(page)
    login.open()
    return login.login_and_open_inventory(username, settings.ui_password.get_secret_value())


def test_standard_user_completes_checkout(page: Page) -> None:
    inventory = _login(page, get_settings().ui_username)
    inventory.add_to_cart("sauce-labs-backpack")
    cart = inventory.open_cart()
    expect(cart.items).to_have_text(["Sauce Labs Backpack"])
    info = cart.checkout()
    info.fill_customer("QA", "Automation", "220000")
    overview = info.continue_to_overview()
    expect(page.locator('[data-test="total-label"]')).to_contain_text("Total:")
    complete = overview.finish()
    assert complete.header() == "Thank you for your order!"


def test_locked_out_user_sees_error(page: Page) -> None:
    login = LoginPage(page)
    login.open()
    login.login("locked_out_user", get_settings().ui_password.get_secret_value())
    assert "locked out" in login.error_message()


def test_checkout_requires_postal_code(page: Page) -> None:
    inventory = _login(page, get_settings().ui_username)
    inventory.add_to_cart("sauce-labs-backpack")
    info = inventory.open_cart().checkout()
    info.fill_customer("QA", "Automation", "")
    info.submit()
    assert "Postal Code is required" in info.error_message()
