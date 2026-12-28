"""The header that every Toolshop page has."""

from dataclasses import dataclass, field

from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class Header:
    """The main menu, with the link to the cart. An empty cart has no link."""

    page: BrowserPage
    cart_link: Element = field(init=False)
    cart_badge: Element = field(init=False)

    def __post_init__(self) -> None:
        self.cart_link = self.page.by_test_id("nav-cart")
        self.cart_badge = self.page.by_test_id("cart-quantity")
