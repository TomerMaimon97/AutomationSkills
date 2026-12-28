"""The customer details of a SauceDemo order."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.saucedemo.checkout_details_page import Customer
from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CheckoutDetailsPage(ShopPage):
    """The first step of checkout: who receives the order."""

    path: ClassVar[str] = "/checkout-step-one.html"
    first_name: Element = field(init=False)
    last_name: Element = field(init=False)
    postal_code: Element = field(init=False)
    submit: Element = field(init=False)
    error: Element = field(init=False)

    def __post_init__(self) -> None:
        ShopPage.__post_init__(self)
        self.first_name = self.page.by_test_id("firstName")
        self.last_name = self.page.by_test_id("lastName")
        self.postal_code = self.page.by_test_id("postalCode")
        self.submit = self.page.by_test_id("continue")
        self.error = self.page.by_test_id("error")

    def enter(self, customer: Customer) -> None:
        """Send the customer's details."""
        with AllureReport.step(Step.ENTER_CUSTOMER):
            self.first_name.fill(customer.first_name)
            self.last_name.fill(customer.last_name)
            self.postal_code.fill(customer.postal_code)
            self.submit.click()
