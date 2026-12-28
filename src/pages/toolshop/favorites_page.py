"""The Toolshop favourites page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class FavoritesPage(BasePage):
    """The favourite products of the signed-in customer.

    It says that there are none until its list has loaded.
    """

    path: ClassVar[str] = "/account/favorites"
    product_names: Element = field(init=False)
    delete: Element = field(init=False)
    empty_message: Element = field(init=False)

    def __post_init__(self) -> None:
        self.product_names = self.page.by_test_id("product-name")
        self.delete = self.page.by_test_id("delete")
        self.empty_message = self.page.by_css("app-favorites .col > div:not(.card)")

    def remove_only_favorite(self) -> None:
        """Remove the favourite, when the list has exactly one."""
        with AllureReport.step(Step.REMOVE_ONLY_FAVORITE):
            self.delete.click()
