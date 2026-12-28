"""The SauceDemo product list."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.saucedemo.inventory_page import Product, SortOrder
from src.frontend.pages.saucedemo.shop_page import ShopPage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class InventoryPage(ShopPage):
    """The product list shown after signing in."""

    path: ClassVar[str] = "/inventory.html"
    sort_list: Element = field(init=False)

    def __post_init__(self) -> None:
        ShopPage.__post_init__(self)
        self.sort_list = self.page.by_test_id("product-sort-container")

    def sort_by(self, order: SortOrder) -> None:
        """Choose how the products are sorted."""
        with AllureReport.step(Step.SORT_PRODUCTS.format(order=order.name)):
            self.sort_list.select(order)

    def add_button(self, product: Product) -> Element:
        """Return the button that puts a product in the cart."""
        return self.page.by_test_id(f"add-to-cart-{product.slug}")

    def add(self, product: Product) -> None:
        """Put a product in the cart."""
        with AllureReport.step(Step.CHOOSE_PRODUCT.format(name=product.name)):
            self.add_button(product).click()
