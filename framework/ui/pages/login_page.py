"""Page object for the SauceDemo login screen."""

from __future__ import annotations

from framework.ui.pages.base_page import BasePage
from framework.ui.pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    PATH = "/"

    def open(self) -> None:
        self.page.goto(self.PATH)

    def login(self, username: str, password: str) -> None:
        self.page.locator('[data-test="username"]').fill(username)
        self.page.locator('[data-test="password"]').fill(password)
        self.page.locator('[data-test="login-button"]').click()

    def login_and_open_inventory(self, username: str, password: str) -> InventoryPage:
        self.login(username, password)
        self.page.wait_for_url("**/inventory.html")
        return InventoryPage(self.page)

    def error_message(self) -> str:
        return self.page.locator('[data-test="error"]').inner_text()
