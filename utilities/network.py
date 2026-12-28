"""Control over the browser's network traffic."""

import allure
from playwright.sync_api import Page

from resources.messages import Step
from utilities.integrations.allure_report import AllureReport
from utilities.types.json import Json


class BrowserNetwork:
    """The network traffic of one page. Set it up before the traffic starts."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._report = AllureReport()

    def mock_json(self, url: str, data: Json, status: int = 200) -> None:
        """Answer matching requests with this data, whatever HTTP method they use."""
        with allure.step(Step.MOCK.format(url=url)):
            self._report.attach_json(url, data)
            self._page.route(url, lambda route: route.fulfill(status=status, json=data))
