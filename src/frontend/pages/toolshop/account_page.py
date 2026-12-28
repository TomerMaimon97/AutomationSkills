"""The Toolshop My account page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class AccountPage(BasePage):
    """The start page of a signed-in customer, with the account menu."""

    path: ClassVar[str] = "/account"
    title: Element = field(init=False)
    menu: Element = field(init=False)
    sign_out_link: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_test_id("page-title")
        self.menu = self.page.by_test_id("nav-menu")
        self.sign_out_link = self.page.by_test_id("nav-sign-out")

    def sign_out(self) -> None:
        """Sign out through the account menu."""
        with AllureReport.step(Step.LOG_OUT):
            self.menu.click()
            self.sign_out_link.click()
