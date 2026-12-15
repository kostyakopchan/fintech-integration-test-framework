"""Page object for the shopping cart screen."""

from __future__ import annotations

from playwright.async_api import Locator

from framework.ui.pages.base_page import BasePage
from framework.ui.pages.checkout_page import CheckoutInfoPage


class CartPage(BasePage):
    PATH = "/cart.html"

    @property
    def items(self) -> Locator:
        return self.page.locator('[data-test="inventory-item-name"]')

    def item_names(self) -> list[str]:
        return self.page.locator('[data-test="inventory-item-name"]').all_inner_texts()

    def checkout(self) -> CheckoutInfoPage:
        self.page.locator('[data-test="checkout"]').click()
        self.page.wait_for_url("**/checkout-step-one.html")
        return CheckoutInfoPage(self.page)
