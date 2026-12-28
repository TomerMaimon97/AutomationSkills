"""Playwright integration: the network traffic of a page."""

from contextlib import AbstractContextManager

from playwright.sync_api import Page

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.json import Json
from utilities.types.request import AwaitedRequest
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

    def expect_response(self, url: str) -> AbstractContextManager[AwaitedResponse]:
        """Wait for a matching response to whatever happens inside the ``with`` block."""
        return self._page.expect_response(url)

    def expect_request(self, url: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a matching request from whatever happens inside the ``with`` block."""
        return self._page.expect_request(url)
