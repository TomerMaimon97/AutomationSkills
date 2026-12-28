"""Playwright integration: a request whose answer a test holds back."""

from contextlib import suppress

from playwright.sync_api import Error, Page, Route

from resources.messages import Failure
from utilities.types.json import Json


class HeldRequest:
    """The first matching request of a page, which gets no answer until the test gives it.

    Example:
        held = network.hold_first(UrlPattern.PRODUCT_LIST)
        ...  # Do what sends the request, and what must overtake its answer.
        held.answer(MOCKED_FIRST_LIST.as_json())
    """

    _drawn = "() => new Promise(done => requestAnimationFrame(() => setTimeout(done)))"

    def __init__(self, page: Page) -> None:
        self._page = page
        self._route: Route | None = None

    def hold(self, route: Route) -> None:
        """Keep a request without answering it."""
        self._route = route

    def answer(self, data: Json) -> None:
        """Answer now, and wait until the page has dealt with it.

        A page may have cancelled the request by now. Then there is nothing to wait for.
        """
        if self._route is None:
            raise LookupError(Failure.NOTHING_HELD)
        with suppress(Error):
            self._route.fulfill(json=data)
        response = self._route.request.response()
        if response is not None:
            response.finished()
        self._page.evaluate(self._drawn)
