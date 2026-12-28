"""The SauceDemo cart."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CartPage(ShopPage):
    """The chosen products, before checkout."""

    path: ClassVar[str] = "/cart.html"
    quantities: Element = field(init=False)
    continue_shopping: Element = field(init=False)
    checkout: Element = field(init=False)

    def __post_init__(self) -> None:
        ShopPage.__post_init__(self)
        self.quantities = self.page.by_test_id("item-quantity")
        self.continue_shopping = self.page.by_test_id("continue-shopping")
        self.checkout = self.page.by_test_id("checkout")
