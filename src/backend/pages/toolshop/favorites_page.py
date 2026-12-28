"""The favourites page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class FavoritesPage:
    """Calls about a customer's favourite products. Tests decide what to check."""

    api: ApiClient

    def add(self, product_id: str, token: str) -> Response:
        """Add a product to the favourites."""
        with AllureReport.step(Step.ADD_FAVORITE.format(product_id=product_id)):
            return self.api.post(ApiPath.FAVORITES, {"product_id": product_id}, token=token)

    def list_own(self, token: str | None) -> Response:
        """List the favourites of the customer that the token belongs to."""
        with AllureReport.step(Step.LIST_FAVORITES):
            return self.api.get(ApiPath.FAVORITES, token=token)

    def read(self, favorite_id: str, token: str) -> Response:
        """Read one favourite."""
        with AllureReport.step(Step.READ_FAVORITE.format(favorite_id=favorite_id)):
            return self.api.get(ApiPath.FAVORITE.format(favorite_id=favorite_id), token=token)

    def remove(self, favorite_id: str, token: str) -> Response:
        """Remove one favourite."""
        with AllureReport.step(Step.REMOVE_FAVORITE.format(favorite_id=favorite_id)):
            return self.api.delete(ApiPath.FAVORITE.format(favorite_id=favorite_id), token=token)
