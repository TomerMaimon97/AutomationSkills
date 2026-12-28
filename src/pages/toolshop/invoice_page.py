"""The Toolshop page of one invoice."""

import re
from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.toolshop.payment_page import CreditCard
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class InvoicePage(BasePage):
    """The details of one invoice of the signed-in customer."""

    path: ClassVar[str] = "/account/invoices/{invoice_id}"
    number: Element = field(init=False)
    payment_method: Element = field(init=False)
    content: Element = field(init=False)
    fields: Element = field(init=False)

    def __post_init__(self) -> None:
        self.number = self.page.by_test_id("invoice-number")
        self.payment_method = self.page.by_test_id("payment-method")
        self.content = self.page.by_css("app-details")
        self.fields = self.content.by_css("input")

    def open_invoice(self, invoice_id: str) -> None:
        """Open the page of this invoice."""
        path = self.path.format(invoice_id=invoice_id)
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)

    def shows_card(self, card: CreditCard) -> tuple[bool, bool]:
        """Return whether the page shows the full card number, and the CVV, but neither of them."""
        # Every field and line apart, so that digits of two of them never form one number.
        shown = [*self.fields.values, *self.content.text.splitlines()]
        number = re.sub(r"\D", "", card.credit_card_number)
        return (
            any(number in re.sub(r"[\s-]", "", text) for text in shown),
            any(re.search(rf"(?<!\d){card.cvv}(?!\d)", text) for text in shown),
        )
