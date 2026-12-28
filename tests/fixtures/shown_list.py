"""Reading of the product list that a Toolshop page shows."""

from collections.abc import Callable

from resources.messages import Check
from resources.names import UrlPattern
from src.backend.types.toolshop.products_page import ListedPage
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


class ShownList:
    """Does something that loads a product list, and compares the page with the shop's answer.

    Example:
        listing = shown_list.after(lambda: home_page.pagination.open(3), home_page.product_names)
    """

    def __init__(self, network: BrowserNetwork) -> None:
        self._network = network

    def after(self, action: Callable[[], None], names: Element) -> ListedPage:
        """Return the list that the action loads, once the page shows exactly its products."""
        with self._network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            action()
        listing = Verify.response(answer.value).has_status(200).fits(ListedPage)
        Verify.element(names, Check.PRODUCT_NAMES).has_texts(listing.names)
        return listing
