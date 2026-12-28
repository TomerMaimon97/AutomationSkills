"""The overview of a SauceDemo order."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import ClassVar

from resources.messages import Step
from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CheckoutOverviewPage(ShopPage):
    """The second step of checkout: the products and what they cost together."""

    path: ClassVar[str] = "/checkout-step-two.html"
    item_total_line: Element = field(init=False)
    tax_line: Element = field(init=False)
    total_line: Element = field(init=False)
    finish_button: Element = field(init=False)

    def __post_init__(self) -> None:
        ShopPage.__post_init__(self)
        self.item_total_line = self.page.by_test_id("subtotal-label")
        self.tax_line = self.page.by_test_id("tax-label")
        self.total_line = self.page.by_test_id("total-label")
        self.finish_button = self.page.by_test_id("finish")

    @property
    def item_total(self) -> Decimal:
        """The price of all products, without tax."""
        return self._amount(self.item_total_line)

    @property
    def tax(self) -> Decimal:
        """The tax on the order."""
        return self._amount(self.tax_line)

    @property
    def total(self) -> Decimal:
        """What the customer pays."""
        return self._amount(self.total_line)

    def finish(self) -> None:
        """Place the order."""
        with AllureReport.step(Step.FINISH_ORDER):
            self.finish_button.click()

    @staticmethod
    def _amount(line: Element) -> Decimal:
        """Read the number after the dollar sign, as in ``Tax: $3.20``."""
        return Decimal(line.text.rpartition("$")[2])
