"""The Toolshop home page, with the product list and search."""

from dataclasses import dataclass, field

import allure
from playwright.sync_api import Locator

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage


@dataclass(slots=True)
class HomePage(BasePage):
    """The product list and its search box."""

    search_box: Locator = field(init=False)
    search_button: Locator = field(init=False)
    search_caption: Locator = field(init=False)
    product_names: Locator = field(init=False)
    no_results: Locator = field(init=False)

    def __post_init__(self) -> None:
        self.search_box = self.page.get_by_test_id("search-query")
        self.search_button = self.page.get_by_test_id("search-submit")
        self.search_caption = self.page.get_by_test_id("search-caption")
        self.product_names = self.page.get_by_test_id("product-name")
        self.no_results = self.page.get_by_test_id("no-results")

    def open(self) -> None:
        """Open the shop and wait for its first product list.

        A list that arrives after a search would replace the results (see HOME-DEFECT-01).
        """
        BasePage.open(self)
        self.product_names.first.wait_for()

    def search(self, text: str) -> None:
        """Search for products by text."""
        with allure.step(Step.SEARCH_SHOP.format(text=text)):
            self.search_box.fill(text)
            self.search_button.click()
