"""The invoices page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.invoices_page import Guest, Order, OrderStatus
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.json import Json
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class InvoicesPage:
    """Calls about orders, which cannot be deleted. Tests decide what to check."""

    api: ApiClient

    def place_order(self, order: Order, token: str) -> Response:
        """Order a cart as the customer that the token belongs to."""
        with AllureReport.step(Step.PLACE_ORDER):
            return self.api.post(ApiPath.INVOICES, order.as_json(), token=token)

    def place_guest_order(self, order: Order, guest: Guest) -> Response:
        """Order a cart without an account."""
        with AllureReport.step(Step.PLACE_GUEST_ORDER):
            return self.api.post(ApiPath.GUEST_INVOICES, order.as_guest_json(guest))

    def list_own(self, token: str | None) -> Response:
        """List the invoices of the customer that the token belongs to."""
        with AllureReport.step(Step.LIST_INVOICES):
            return self.api.get(ApiPath.INVOICES, token=token)

    def search(self, text: str, token: str) -> Response:
        """Search the customer's invoices, for example by invoice number."""
        with AllureReport.step(Step.SEARCH_INVOICES.format(text=text)):
            return self.api.get(ApiPath.INVOICE_SEARCH, {"q": text}, token=token)

    def read(self, invoice_id: str, token: str) -> Response:
        """Read one invoice."""
        with AllureReport.step(Step.READ_INVOICE.format(invoice_id=invoice_id)):
            return self.api.get(ApiPath.INVOICE.format(invoice_id=invoice_id), token=token)

    def download_pdf(self, invoice_id: str, token: str | None) -> Response:
        """Download the PDF of an invoice, which only its owner may do."""
        with AllureReport.step(Step.DOWNLOAD_INVOICE.format(invoice_id=invoice_id)):
            return self.api.get(ApiPath.INVOICE_PDF.format(invoice_id=invoice_id), token=token)

    def place_raw(self, payload: Json, token: str) -> Response:
        """Place an order with a raw body, to send extra fields such as a total to tamper with."""
        with AllureReport.step(Step.PLACE_ORDER):
            return self.api.post(ApiPath.INVOICES, payload, token=token)

    def replace(self, invoice_id: str, order: Order, token: str) -> Response:
        """Replace the order details of an invoice."""
        with AllureReport.step(Step.REPLACE_INVOICE.format(invoice_id=invoice_id)):
            return self.api.put(
                ApiPath.INVOICE.format(invoice_id=invoice_id), order.as_json(), token=token
            )

    def change_street(
        self, invoice_id: str, order: Order, token: str, *, is_whole: bool
    ) -> Response:
        """Save the street of this order, by sending all its details or only the street."""
        if is_whole:
            return self.replace(invoice_id, order, token)
        with AllureReport.step(Step.CHANGE_INVOICE_STREET.format(invoice_id=invoice_id)):
            return self.api.patch(
                ApiPath.INVOICE.format(invoice_id=invoice_id),
                {"billing_street": order.address.street},
                token=token,
            )

    def change_status(
        self, invoice_id: str, status: OrderStatus, reason: str, token: str
    ) -> Response:
        """Change the status of an order."""
        with AllureReport.step(
            Step.CHANGE_ORDER_STATUS.format(invoice_id=invoice_id, status=status)
        ):
            return self.api.put(
                ApiPath.INVOICE_STATUS.format(invoice_id=invoice_id),
                {"status": status, "status_message": reason},
                token=token,
            )
