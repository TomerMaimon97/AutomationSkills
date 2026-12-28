"""The SauceDemo sign-in page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.saucedemo.login_page import User
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class LoginPage(BasePage):
    """The sign-in form, which is also where signed-out visitors end up."""

    path: ClassVar[str] = "/"
    username: Element = field(init=False)
    password: Element = field(init=False)
    submit: Element = field(init=False)
    error: Element = field(init=False)

    def __post_init__(self) -> None:
        self.username = self.page.by_test_id("username")
        self.password = self.page.by_test_id("password")
        self.submit = self.page.by_test_id("login-button")
        self.error = self.page.by_test_id("error")

    def sign_in(self, user: User) -> None:
        """Send the user's name and password."""
        with AllureReport.step(Step.SIGN_IN_AS.format(username=user.username)):
            self.username.fill(user.username)
            self.password.fill_secret(user.password)
            self.submit.click()
