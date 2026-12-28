"""The Toolshop page of one product."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.components.header import Header
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class ProductPage(BasePage):
    """A product, with the button that puts it in the cart."""

    path: ClassVar[str] = "/product/{product_id}"
    header: Header = field(init=False)
    quantity: Element = field(init=False)
    add_to_cart: Element = field(init=False)
    add_to_favorites: Element = field(init=False)
    messages: Element = field(init=False)

    def __post_init__(self) -> None:
        self.header = Header(self.page)
        self.quantity = self.page.by_test_id("quantity")
        self.add_to_cart = self.page.by_test_id("add-to-cart")
        self.add_to_favorites = self.page.by_test_id("add-to-favorites")
        self.messages = self.page.by_css("#toast-container [role=alert]")

    def open_product(self, product_id: str) -> None:
        """Open the page of this product."""
        path = self.path.format(product_id=product_id)
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)

    def buy(self, quantity: int) -> None:
        """Put this many of the product in the cart."""
        with AllureReport.step(Step.BUY_PRODUCT.format(quantity=quantity)):
            self.quantity.fill(str(quantity))
            self.add_to_cart.click()

    def mark_as_favorite(self) -> None:
        """Add the product to the customer's favourites."""
        with AllureReport.step(Step.MARK_AS_FAVORITE):
            self.add_to_favorites.click()
