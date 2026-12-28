"""The invoices page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.invoices_page import Guest, Order
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class InvoicesPage:
    """Calls that place orders, which cannot be deleted. Tests decide what to check."""

    api: ApiClient

    def place_order(self, order: Order, token: str) -> Response:
        """Order a cart as the customer that the token belongs to."""
        with AllureReport.step(Step.PLACE_ORDER):
            return self.api.post(ApiPath.INVOICES, order.as_json(), token=token)

    def place_guest_order(self, order: Order, guest: Guest) -> Response:
        """Order a cart without an account."""
        with AllureReport.step(Step.PLACE_GUEST_ORDER):
            return self.api.post(ApiPath.GUEST_INVOICES, order.as_guest_json(guest))
