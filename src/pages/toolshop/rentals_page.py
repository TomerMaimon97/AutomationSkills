"""The Toolshop rentals page."""

import re
from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RentalsPage(BasePage):
    """The products for rent. Each has a page of its own, which is the product page."""

    path: ClassVar[str] = "/rentals"
    names: Element = field(init=False)
    descriptions: Element = field(init=False)
    pictures: Element = field(init=False)

    def __post_init__(self) -> None:
        rentals = self.page.by_test_id(re.compile(r"^product-"))
        self.names = rentals.by_css(".card-title")
        self.descriptions = rentals.by_css(".card-text")
        self.pictures = rentals.by_css("img")

    def choose_rental(self, product_id: str | int) -> None:
        """Open the page of a rental in the list."""
        with AllureReport.step(Step.OPEN_LISTED_PRODUCT.format(product_id=product_id)):
            self.page.by_test_id(f"product-{product_id}").click()
