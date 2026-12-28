"""The Toolshop login page, with the TOTP step."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.names import StorageKey
from resources.types.toolshop.users_page import Account
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class LoginPage(BasePage):
    """The sign-in form, and the code form that follows it when TOTP is on."""

    path: ClassVar[str] = "/auth/login"
    email: Element = field(init=False)
    password: Element = field(init=False)
    submit: Element = field(init=False)
    error: Element = field(init=False)
    code: Element = field(init=False)
    verify_code: Element = field(init=False)

    def __post_init__(self) -> None:
        self.email = self.page.by_test_id("email")
        self.password = self.page.by_test_id("password")
        self.submit = self.page.by_test_id("login-submit")
        self.error = self.page.by_test_id("login-error")
        self.code = self.page.by_test_id("totp-code")
        self.verify_code = self.page.by_test_id("verify-totp")

    @property
    def has_session(self) -> bool:
        """Whether the browser stores an access token."""
        return self.page.has_stored(StorageKey.SESSION)

    def sign_in(self, account: Account) -> None:
        """Send the account's email and password."""
        with AllureReport.step(Step.LOG_IN):
            self.email.fill(account.email)
            self.password.fill_secret(account.password)
            self.submit.click()

    def enter_code(self, code: str) -> None:
        """Send a TOTP code, once the page asks for one."""
        with AllureReport.step(Step.LOG_IN_WITH_CODE):
            self.code.fill_secret(code)
            self.verify_code.click()

    def use_session(self, token: str) -> None:
        """Store a token as the shop does after a sign-in. The next page opened uses it."""
        with AllureReport.step(Step.USE_SESSION):
            self.page.store(StorageKey.SESSION, token)
