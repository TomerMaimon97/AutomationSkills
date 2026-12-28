"""The sign-in page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class SignInPage(BasePage):
    """The sign-in page. On this computer it needs no account."""

    path: ClassVar[str] = "/sign-in"
    submit: Element = field(init=False)
    signed_in: Element = field(init=False)

    def __post_init__(self) -> None:
        self.submit = self.page.by_role("button", "Sign in on this computer")
        self.signed_in = self.page.by_role("heading", "You are signed in")

    def sign_in(self) -> None:
        """Sign in as the owner. It lasts as long as the tab."""
        with AllureReport.step(Step.SIGN_IN_HERE):
            self.open()
            self.submit.click()
            self.signed_in.wait_for()
