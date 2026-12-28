"""The Toolshop profile page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.toolshop.account_page import PasswordChange
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class ProfilePage(BasePage):
    """The details of the signed-in customer, and below them the form for a new password.

    The saved details arrive after the form does and replace what was typed, so wait for one
    of them, such as the email, before entering anything.
    """

    path: ClassVar[str] = "/account/profile"
    email: Element = field(init=False)
    phone: Element = field(init=False)
    update: Element = field(init=False)
    profile_message: Element = field(init=False)
    current_password: Element = field(init=False)
    new_password: Element = field(init=False)
    confirm_password: Element = field(init=False)
    change: Element = field(init=False)
    password_message: Element = field(init=False)

    def __post_init__(self) -> None:
        self.email = self.page.by_test_id("email")
        self.phone = self.page.by_test_id("phone")
        self.update = self.page.by_test_id("update-profile-submit")
        self.current_password = self.page.by_test_id("current-password")
        self.new_password = self.page.by_test_id("new-password")
        self.confirm_password = self.page.by_test_id("new-password-confirm")
        self.change = self.page.by_test_id("change-password-submit")
        # Each form shows its own message, a success or an error, for five seconds.
        message = "form:has([data-test='{button}']) [role=alert]"
        self.profile_message = self.page.by_css(message.format(button="update-profile-submit"))
        self.password_message = self.page.by_css(message.format(button="change-password-submit"))

    def save_phone(self, phone: str) -> None:
        """Change only the phone number and save the profile."""
        with AllureReport.step(Step.SAVE_PHONE):
            self.phone.fill(phone)
            self.update.click()

    def change_password(self, change: PasswordChange) -> None:
        """Send the form for a new password."""
        with AllureReport.step(Step.CHANGE_PASSWORD):
            self.current_password.fill_secret(change.current)
            self.new_password.fill_secret(change.new)
            self.confirm_password.fill_secret(change.confirmation)
            self.change.click()
