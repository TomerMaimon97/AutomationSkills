"""Reading of the product list that a Toolshop page shows."""

from resources.messages import Check
from src.backend.types.toolshop.products_page import ListedPage
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.types.response import Response
from utilities.verifications.verify import Verify


class ShownList:
    """Compares the product list on the page with the shop's answer.

    Example:
        with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            pagination.open(3)
        listing = toolshop.shown_list.read(answer.value, product_names)
    """

    def read(self, answer: Response, names: Element) -> ListedPage:
        """Return the list in the answer, once the page shows exactly its products."""
        listing = Verify.response(answer).has_status(200).fits(ListedPage)
        Verify.element(names, Check.PRODUCT_NAMES).has_texts(listing.names)
        return listing
