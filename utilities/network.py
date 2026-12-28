"""Control over the browser's network traffic. Call these before the traffic starts."""

import allure
from playwright.sync_api import Page

from resources.messages import Step
from utilities.integrations.allure_report import attach_json
from utilities.types.json import Json


def mock_json(page: Page, url: str, data: Json, status: int = 200) -> None:
    """Answer matching requests with this data, whatever HTTP method they use."""
    with allure.step(Step.MOCK.format(url=url)):
        attach_json(url, data)
        page.route(url, lambda route: route.fulfill(status=status, json=data))
