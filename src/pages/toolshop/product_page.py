"""The Toolshop page of one product."""

import re
from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.names import Key
from src.components.header import Header
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class ProductPage(BasePage):
    """A product, with the button that puts it in the cart.

    A rental has a slider for its hours instead of the quantity.
    """

    path: ClassVar[str] = "/product/{product_id}"
    header: Header = field(init=False)
    name: Element = field(init=False)
    category: Element = field(init=False)
    brand: Element = field(init=False)
    price_line: Element = field(init=False)
    price: Element = field(init=False)
    total_price: Element = field(init=False)
    description: Element = field(init=False)
    co2_rating: Element = field(init=False)
    eco_badge: Element = field(init=False)
    out_of_stock: Element = field(init=False)
    specifications: Element = field(init=False)
    related_names: Element = field(init=False)
    quantity: Element = field(init=False)
    less: Element = field(init=False)
    more: Element = field(init=False)
    duration: Element = field(init=False)
    duration_handle: Element = field(init=False)
    add_to_cart: Element = field(init=False)
    add_to_favorites: Element = field(init=False)
    messages: Element = field(init=False)

    def __post_init__(self) -> None:
        self.header = Header(self.page)
        self.name = self.page.by_test_id("product-name")
        self.category = self.page.by_css("app-detail [aria-label='category']")
        self.brand = self.page.by_css("app-detail [aria-label='brand']")
        self.price_line = self.page.by_css("app-detail .price-section")
        self.price = self.page.by_test_id("unit-price")
        self.total_price = self.page.by_css("#total-price")
        self.description = self.page.by_test_id("product-description")
        self.co2_rating = self.page.by_test_id("co2-rating-badge").by_css(".active")
        self.eco_badge = self.page.by_test_id("eco-badge")
        self.out_of_stock = self.page.by_test_id("out-of-stock")
        self.specifications = self.page.by_test_id("spec-row")
        self.related_names = self.page.by_css("app-detail a.card .card-title")
        self.quantity = self.page.by_test_id("quantity")
        self.less = self.page.by_test_id("decrease-quantity")
        self.more = self.page.by_test_id("increase-quantity")
        self.duration = self.page.by_css("#duration")
        self.duration_handle = self.page.by_css("app-detail .ngx-slider-pointer-min")
        self.add_to_cart = self.page.by_test_id("add-to-cart")
        self.add_to_favorites = self.page.by_test_id("add-to-favorites")
        self.messages = self.page.by_css("#toast-container [role=alert]")

    def open_product(self, product_id: str | int) -> None:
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

    def choose_related(self, name: str) -> None:
        """Open the page of a related product, by its full name."""
        title = self.related_names.filter(has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"))
        with AllureReport.step(Step.OPEN_LISTED_PRODUCT.format(product_id=name)):
            title.click()

    def change_duration(self, key: Key, times: int = 1) -> None:
        """Change the hours of a rental with the keyboard, one step per press."""
        with AllureReport.step(Step.CHANGE_DURATION.format(key=key, times=times)):
            for _ in range(times):
                self.duration_handle.press(key)
