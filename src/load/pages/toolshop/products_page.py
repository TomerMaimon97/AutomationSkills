"""Load scenario of the Toolshop products page: visitors who search."""

from resources.names import ApiPath
from resources.test_data.toolshop.products_page import SEARCH_TEXT
from utilities.integrations.locust_utils.locust_user import LoadUser


class SearchingVisitor(LoadUser):
    """Searches for the same product again and again."""

    def visit(self) -> None:
        """Search once."""
        self.get(ApiPath.PRODUCT_SEARCH, {"q": SEARCH_TEXT})
