"""Playwright integration: the network traffic of a page."""

from collections.abc import Collection
from contextlib import AbstractContextManager

from playwright.sync_api import Page, Request

from resources.messages import Step
from resources.names import READING_METHODS, UrlPattern
from src.shared.types.environment import Environment
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_guard import ChangeGuard
from utilities.types.json import Json
from utilities.types.request import AllowedChange, AwaitedRequest
from utilities.types.response import AwaitedResponse


class BrowserNetwork:
    """The network traffic of one page. Set it up before the traffic starts."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._report = AllureReport()

    def mock_json(self, url: str, data: Json, status: int = 200) -> None:
        """Answer matching requests with this data, whatever HTTP method they use."""
        with self._report.step(Step.MOCK.format(url=url)):
            self._report.attach_json(url, data)
            self._page.route(url, lambda route: route.fulfill(status=status, json=data))

    def stop_mocking(self, url: str) -> None:
        """Let matching requests reach the site again."""
        self._page.unroute(url)

    def mock_no_answer(self, url: str) -> None:
        """Break the connection of matching requests."""
        with self._report.step(Step.MOCK_NO_ANSWER.format(url=url)):
            self._page.route(url, lambda route: route.abort())

    def allow_only(self, allowed: Collection[AllowedChange], environment: Environment) -> list[str]:
        """Stop every other request that could change something, in every tab of the test.

        Mocks go first, whether they are set before or after this. Returns a list that grows
        with each stopped request to the site itself, so a test can fail because of it.
        """
        guard = ChangeGuard(environment, allowed)
        # A tab's own routes, which the mocks are, always go before those of the context.
        self._page.context.route(UrlPattern.ANY, guard.decide)
        return guard.stopped

    def record_changes(self, api_url: str) -> list[str]:
        """Return a list that grows with each request that could change something in an API.

        Each entry is a method and a path, without the data.
        """
        sent: list[str] = []

        def record(request: Request) -> None:
            if request.url.startswith(api_url) and request.method not in READING_METHODS:
                sent.append(f"{request.method} {request.url.removeprefix(api_url)}")

        self._page.on("request", record)
        return sent

    def expect_response(self, url: str) -> AbstractContextManager[AwaitedResponse]:
        """Wait for a matching response to whatever happens inside the ``with`` block."""
        return self._page.expect_response(url)

    def expect_request(self, url: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a matching request from whatever happens inside the ``with`` block."""
        return self._page.expect_request(url)

    def expect_no_answer(self, path: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a request to this path whose connection breaks inside the ``with`` block."""
        return self._page.expect_event("requestfailed", lambda request: path in request.url)
