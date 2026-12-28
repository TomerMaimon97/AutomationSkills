"""The one way to verify something, in every test and fixture."""

from collections.abc import Collection

from resources.messages import Check
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.types.request import Request
from utilities.types.response import Response
from utilities.verifications.element_verifier import ElementVerifier
from utilities.verifications.items_verifier import ItemsVerifier
from utilities.verifications.page_verifier import PageVerifier
from utilities.verifications.request_verifier import RequestVerifier
from utilities.verifications.response_verifier import ResponseVerifier
from utilities.verifications.soft_verifier import SoftVerifier
from utilities.verifications.value_verifier import ValueVerifier


class Verify:
    """Constructs the verifier that fits what is checked.

    Example:
        products = Verify.response(answer).has_status(200).fits(ProductList)
        Verify.value(products.total, Check.TOTAL).equals(0)
    """

    @staticmethod
    def response(response: Response) -> ResponseVerifier:
        """Verify an API response. Failures hide its secrets."""
        return ResponseVerifier(response)

    @staticmethod
    def request(request: Request) -> RequestVerifier:
        """Verify a request that the browser sent. Failures never show its headers."""
        return RequestVerifier(request)

    @staticmethod
    def element(element: Element, description: str) -> ElementVerifier:
        """Verify elements of a page. Waits and retries."""
        return ElementVerifier(element, description)

    @staticmethod
    def page(page: BrowserPage) -> PageVerifier:
        """Verify where a browser tab is. Waits and retries."""
        return PageVerifier(page)

    @staticmethod
    def value(actual: object, description: str = Check.VALUE) -> ValueVerifier:
        """Verify one value. Failures print it, so never pass a secret."""
        return ValueVerifier(actual, description)

    @staticmethod
    def items[Item](items: Collection[Item]) -> ItemsVerifier[Item]:
        """Verify a collection of items. Failures print them, so never pass a secret."""
        return ItemsVerifier(items)

    @staticmethod
    def softly() -> SoftVerifier:
        """Verify several things in a ``with`` block, and report all failures together."""
        return SoftVerifier()
