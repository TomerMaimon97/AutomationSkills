"""The categories page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class CategoriesPage:
    """Calls that read categories. Tests decide what to check in the responses."""

    api: ApiClient

    def list_tree(self) -> Response:
        """List the main categories, each with its subcategories."""
        with AllureReport.step(Step.LIST_CATEGORIES):
            return self.api.get(ApiPath.CATEGORY_TREE)
