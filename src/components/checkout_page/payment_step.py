"""The last step of the checkout, with the payment and the confirmation."""

from dataclasses import dataclass, field

from resources.messages import Step
from resources.types.toolshop.payment_page import BuyNowPayLater, Payment, PaymentMethod
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class PaymentStep:
    """The payment form. Confirm must be used twice: to check the payment, then to order."""

    page: BrowserPage
    method: Element = field(init=False)
    confirm: Element = field(init=False)
    approval: Element = field(init=False)
    error: Element = field(init=False)
    confirmation: Element = field(init=False)
    outcome: Element = field(init=False)

    def __post_init__(self) -> None:
        self.method = self.page.by_test_id("payment-method")
        self.confirm = self.page.by_test_id("finish")
        self.approval = self.page.by_test_id("payment-success-message")
        # In the form or in a message that disappears: no requirement says where.
        self.error = self.page.by_css("app-payment .alert-danger, .toast-error").first
        self.confirmation = self.page.by_css("#order-confirmation")
        # Whichever comes after Confirm: the approval or the confirmation.
        self.outcome = self.page.by_css(
            "[data-test='payment-success-message'], #order-confirmation"
        )

    def detail(self, name: str) -> Element:
        """Return the field of one detail, which the page names as the API does."""
        return self.page.by_test_id(name)

    def choose(self, method: PaymentMethod) -> None:
        """Choose how to pay."""
        with AllureReport.step(Step.CHOOSE_PAYMENT.format(method=method)):
            self.method.select(method)

    def enter_details(self, payment: Payment) -> None:
        """Enter the details of the chosen method. Secret ones never appear in output."""
        with AllureReport.step(Step.ENTER_PAYMENT):
            for name, text in payment.details.items():
                if isinstance(payment, BuyNowPayLater):
                    self.detail(name).select(text)
                elif name in payment.secret_details:
                    self.detail(name).fill_secret(text)
                else:
                    self.detail(name).fill(text)

    def approve(self, payment: Payment) -> None:
        """Choose a method, enter its details and have them checked. This orders nothing."""
        self.choose(payment.method)
        self.enter_details(payment)
        with AllureReport.step(Step.APPROVE_PAYMENT):
            self.confirm.click()
            self.approval.wait_for()

    def place_order(self) -> None:
        """Confirm an approved payment, which places a real order unless a test mocks it."""
        with AllureReport.step(Step.CONFIRM_ORDER):
            self.confirm.click()
