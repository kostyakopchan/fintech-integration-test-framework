"""Page object for the inventory (products) screen."""

from __future__ import annotations

from framework.ui.pages.base_page import BasePage
from framework.ui.pages.cart_page import CartPage


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    def add_to_cart(self, product_slug: str) -> None:
        self.page.locator(f'[data-test="add-to-cart-{product_slug}"]').click()

    def open_cart(self) -> CartPage:
        self.page.locator('[data-test="shopping-cart-link"]').click()
        self.page.wait_for_url("**/cart.html")
        return CartPage(self.page)
