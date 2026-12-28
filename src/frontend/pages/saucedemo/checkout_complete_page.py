"""The confirmation of a SauceDemo order."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CheckoutCompletePage(ShopPage):
    """The last step of checkout: the shop thanks the customer."""

    path: ClassVar[str] = "/checkout-complete.html"
    thank_you: Element = field(init=False)

    def __post_init__(self) -> None:
        ShopPage.__post_init__(self)
        self.thank_you = self.page.by_test_id("complete-header")
