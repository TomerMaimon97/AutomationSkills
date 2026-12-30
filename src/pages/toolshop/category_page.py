"""The Toolshop page of one main category."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import ClassVar

from resources.messages import Step
from src.components.header import Header
from src.components.money import Money
from src.components.pagination import Pagination
from src.components.product_filters import ProductFilters
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CategoryPage(BasePage):
    """The products of a main category. It says that there are none until its list has loaded."""

    path: ClassVar[str] = "/category/{slug}"
    header: Header = field(init=False)
    filters: ProductFilters = field(init=False)
    pagination: Pagination = field(init=False)
    heading: Element = field(init=False)
    product_names: Element = field(init=False)
    prices: Element = field(init=False)
    empty_message: Element = field(init=False)

    def __post_init__(self) -> None:
        self.header = Header(self.page)
        self.filters = ProductFilters(self.page)
        self.pagination = Pagination(self.page)
        self.heading = self.page.by_test_id("page-title")
        self.product_names = self.page.by_test_id("product-name")
        self.prices = self.page.by_test_id("product-price")
        self.empty_message = self.page.by_test_id("category-empty")

    @property
    def amounts(self) -> list[Decimal]:
        """The prices on the page as numbers, in the order of the list, read once."""
        return [Money.read(text) for text in self.prices.texts]

    def open_category(self, slug: str) -> None:
        """Open the page of this category, by its name in addresses."""
        path = self.path.format(slug=slug)
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)

    def choose_product(self, product_id: str | int) -> None:
        """Open the page of a product in the list."""
        with AllureReport.step(Step.OPEN_LISTED_PRODUCT.format(product_id=product_id)):
            self.page.by_test_id(f"product-{product_id}").click()
