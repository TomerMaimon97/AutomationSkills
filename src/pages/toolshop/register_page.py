"""The Toolshop register page."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.toolshop.register_page import RegisterField
from resources.types.toolshop.users_page import Account
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RegisterPage(BasePage):
    """The form that creates a customer account."""

    path: ClassVar[str] = "/auth/register"
    first_name: Element = field(init=False)
    last_name: Element = field(init=False)
    birth_date: Element = field(init=False)
    country: Element = field(init=False)
    postcode: Element = field(init=False)
    house_number: Element = field(init=False)
    street: Element = field(init=False)
    city: Element = field(init=False)
    state: Element = field(init=False)
    phone: Element = field(init=False)
    email: Element = field(init=False)
    password: Element = field(init=False)
    submit_button: Element = field(init=False)
    errors: Element = field(init=False)
    refusal: Element = field(init=False)

    def __post_init__(self) -> None:
        self.first_name = self.page.by_test_id("first-name")
        self.last_name = self.page.by_test_id("last-name")
        self.birth_date = self.page.by_test_id("dob")
        self.country = self.page.by_test_id("country")
        self.postcode = self.page.by_test_id("postal_code")
        self.house_number = self.page.by_test_id("house_number")
        self.street = self.page.by_test_id("street")
        self.city = self.page.by_test_id("city")
        self.state = self.page.by_test_id("state")
        self.phone = self.page.by_test_id("phone")
        self.email = self.page.by_test_id("email")
        self.password = self.page.by_test_id("password")
        self.submit_button = self.page.by_test_id("register-submit")
        # What the form itself finds wrong, one alert for each field.
        self.errors = self.page.by_test_id("register-form").by_css("[role=alert]")
        # What the API finds wrong. It has no role.
        self.refusal = self.page.by_test_id("register-error")

    def error(self, name: RegisterField) -> Element:
        """What the form itself finds wrong with one field."""
        return self.page.by_test_id(f"{name}-error")

    def fill_in(self, account: Account, house_number: str) -> None:
        """Enter a new account. The shop looks up its street, city and state.

        Wait for the street before submitting, because the form needs it.
        """
        with AllureReport.step(Step.FILL_IN_ACCOUNT):
            self.first_name.fill(account.first_name)
            self.last_name.fill(account.last_name)
            self.birth_date.fill(account.dob.isoformat())
            self.country.select(account.address.country)
            self.postcode.fill(account.address.postal_code)
            self.house_number.fill(house_number)
            self.phone.fill(account.phone)
            self.email.fill(account.email)
            self.password.fill_secret(account.password)

    def enter(self, name: RegisterField, text: str) -> None:
        """Replace the text of one field. The report shows it, so never enter a password."""
        with AllureReport.step(Step.ENTER_DETAIL.format(text=text, field=name)):
            self.page.by_test_id(name).fill(text)

    def submit(self) -> None:
        """Send the form."""
        with AllureReport.step(Step.REGISTER):
            self.submit_button.click()
