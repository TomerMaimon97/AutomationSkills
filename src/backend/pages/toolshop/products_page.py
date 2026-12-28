"""The products page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class ProductsPage:
    """Calls that read products. Tests decide what to check in the responses."""

    api: ApiClient

    def search(self, text: str, page: int = 1) -> Response:
        """Search for products by text, and return one page of the results."""
        with AllureReport.step(Step.SEARCH_API.format(text=text)):
            return self.api.get(ApiPath.PRODUCT_SEARCH, {"q": text, "page": page})
