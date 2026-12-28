"""The second step of the checkout, where the shopper signs in or continues as a guest."""

from dataclasses import dataclass, field

from resources.messages import Step
from resources.types.toolshop.invoices_page import Guest
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class SignInStep:
    """The guest form. The sign-in form beside it is the one of ``LoginPage``."""

    page: BrowserPage
    sign_in: Element = field(init=False)
    guest_tab: Element = field(init=False)
    email: Element = field(init=False)
    first_name: Element = field(init=False)
    last_name: Element = field(init=False)
    submit: Element = field(init=False)
    email_error: Element = field(init=False)
    first_name_error: Element = field(init=False)
    last_name_error: Element = field(init=False)
    proceed_as_guest: Element = field(init=False)
    proceed: Element = field(init=False)

    def __post_init__(self) -> None:
        self.sign_in = self.page.by_test_id("login-submit")
        self.guest_tab = self.page.by_css("[role=tab][href='#guest-tab']")
        self.email = self.page.by_test_id("guest-email")
        self.first_name = self.page.by_test_id("guest-first-name")
        self.last_name = self.page.by_test_id("guest-last-name")
        self.submit = self.page.by_test_id("guest-submit")
        self.email_error = self.page.by_test_id("guest-email-error")
        self.first_name_error = self.page.by_test_id("guest-first-name-error")
        self.last_name_error = self.page.by_test_id("guest-last-name-error")
        self.proceed_as_guest = self.page.by_test_id("proceed-2-guest")
        self.proceed = self.page.by_test_id("proceed-2")

    def continue_as(self, guest: Guest) -> None:
        """Send the guest form. The guest tab must be open."""
        with AllureReport.step(Step.CONTINUE_AS_GUEST):
            self.email.fill(guest.email)
            self.first_name.fill(guest.first_name)
            self.last_name.fill(guest.last_name)
            self.submit.click()
