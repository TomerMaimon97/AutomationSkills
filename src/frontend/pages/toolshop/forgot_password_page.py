"""The Toolshop forgot-password page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_browser import Element


@dataclass(slots=True)
class ForgotPasswordPage(BasePage):
    """The form that asks for a new password."""

    path: ClassVar[str] = "/auth/forgot-password"
    email: Element = field(init=False)
    submit: Element = field(init=False)
    confirmation: Element = field(init=False)

    def __post_init__(self) -> None:
        self.email = self.page.by_test_id("email")
        self.submit = self.page.by_test_id("forgot-password-submit")
        # Errors are alerts too, so the role alone is not enough.
        self.confirmation = self.page.by_css("[role=alert].alert-success")

    def request_password(self, email: str) -> None:
        """Ask for a new password for the account with this email."""
        with AllureReport.step(Step.FORGOT):
            self.email.fill(email)
            self.submit.click()
