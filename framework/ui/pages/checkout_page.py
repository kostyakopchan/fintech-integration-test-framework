"""Page objects for the three checkout steps."""

from __future__ import annotations

from framework.ui.pages.base_page import BasePage


class CheckoutInfoPage(BasePage):
    PATH = "/checkout-step-one.html"

    def fill_customer(self, first: str, last: str, postal: str) -> None:
        self.page.locator('[data-test="firstName"]').fill(first)
        self.page.locator('[data-test="lastName"]').fill(last)
        self.page.locator('[data-test="postalCode"]').fill(postal)

    def error_message(self) -> str:
        return self.page.locator('[data-test="error"]').inner_text()

    def submit(self) -> None:
        self.page.locator('[data-test="continue"]').click()

    def continue_to_overview(self) -> CheckoutOverviewPage:
        self.submit()
        self.page.wait_for_url("**/checkout-step-two.html")
        return CheckoutOverviewPage(self.page)


class CheckoutOverviewPage(BasePage):
    PATH = "/checkout-step-two.html"

    def total_label(self) -> str:
        return self.page.locator('[data-test="total-label"]').inner_text()

    def finish(self) -> CheckoutCompletePage:
        self.page.locator('[data-test="finish"]').click()
        self.page.wait_for_url("**/checkout-complete.html")
        return CheckoutCompletePage(self.page)


class CheckoutCompletePage(BasePage):
    PATH = "/checkout-complete.html"

    def header(self) -> str:
        return self.page.locator('[data-test="complete-header"]').inner_text()
