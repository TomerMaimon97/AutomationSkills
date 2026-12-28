"""The products page of the Toolshop API."""

from dataclasses import dataclass

import allure
from playwright.sync_api import APIRequestContext, APIResponse

from resources.messages import Step
from resources.names import ApiPath


@dataclass(frozen=True, slots=True)
class ProductsPage:
    """Calls that read products. Tests decide what to check in the responses."""

    request: APIRequestContext

    def search(self, text: str) -> APIResponse:
        """Search for products by text."""
        with allure.step(Step.SEARCH_API.format(text=text)):
            return self.request.get(ApiPath.PRODUCT_SEARCH, params={"q": text})
