"""The payment page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.payment_page import Payment
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class PaymentPage:
    """The check of payment details. It charges nobody and stores nothing."""

    api: ApiClient

    def check(self, payment: Payment) -> Response:
        """Check payment details."""
        with AllureReport.step(Step.CHECK_PAYMENT.format(method=payment.method)):
            return self.api.post(ApiPath.PAYMENT_CHECK, payment.as_json())
