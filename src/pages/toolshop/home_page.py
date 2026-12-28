"""The Toolshop home page, with the product list and search."""

import re
from dataclasses import dataclass, field

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class HomePage(BasePage):
    """The product list and its search box."""

    search_box: Element = field(init=False)
    search_button: Element = field(init=False)
    search_caption: Element = field(init=False)
    search_results: Element = field(init=False)
    product_names: Element = field(init=False)
    no_results: Element = field(init=False)
    category_filters: Element = field(init=False)

    def __post_init__(self) -> None:
        self.search_box = self.page.by_test_id("search-query")
        self.search_button = self.page.by_test_id("search-submit")
        self.search_caption = self.page.by_test_id("search-caption")
        # The list has this ID only once the results of a search have arrived.
        self.search_results = self.page.by_test_id("search_completed")
        self.product_names = self.page.by_test_id("product-name")
        self.no_results = self.page.by_test_id("no-results")
        self.category_filters = self.page.by_test_id(re.compile(r"^category-"))

    def open(self) -> None:
        """Open the shop and wait for its first product list.

        A list that arrives after a search would replace the results (see HOME-DEFECT-01).
        """
        BasePage.open(self)
        self.product_names.first.wait_for()

    def search(self, text: str) -> None:
        """Search for products by text."""
        with AllureReport.step(Step.SEARCH_SHOP.format(text=text)):
            self.search_box.fill(text)
            self.search_button.click()

    def choose_product(self, product_id: str) -> None:
        """Open the page of a product in the list."""
        with AllureReport.step(Step.OPEN_LISTED_PRODUCT.format(product_id=product_id)):
            self.page.by_test_id(f"product-{product_id}").click()
