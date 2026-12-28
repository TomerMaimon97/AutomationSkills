"""Playwright integration: a browser page, its elements and its network traffic.

These classes offer only what the project uses. Add a method here when a page
object or a test needs more of Playwright.
"""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from re import Pattern
from typing import Self

from playwright.sync_api import Locator, Page, expect

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.json import Json
from utilities.types.response import AwaitedResponse


class Element:
    """One or more elements of a page, looked up again each time they are used.

    The ``should`` methods wait and retry. Tests call them through ``ElementVerifier``.
    """

    def __init__(self, locator: Locator) -> None:
        self._locator = locator

    @property
    def first(self) -> Self:
        """The first of the matching elements."""
        return type(self)(self._locator.first)

    def filter(
        self,
        *,
        has_text: str | Pattern[str] | None = None,
        has_not_text: str | Pattern[str] | None = None,
    ) -> Self:
        """Keep only the elements with, or without, this text."""
        return type(self)(self._locator.filter(has_text=has_text, has_not_text=has_not_text))

    def fill(self, text: str) -> None:
        """Replace the text of a field."""
        self._locator.fill(text)

    def click(self) -> None:
        """Click the element once it is ready."""
        self._locator.click()

    def wait_for(self) -> None:
        """Wait until the element is visible."""
        self._locator.wait_for()

    def should_contain_text(self, text: str, description: str) -> None:
        """Fail unless the text comes to include this text."""
        expect(self._locator, description).to_contain_text(text)

    def should_have_texts(self, texts: Sequence[str], description: str) -> None:
        """Fail unless the elements come to have exactly these texts, in order."""
        expect(self._locator, description).to_have_text(texts)

    def should_be_visible(self, description: str) -> None:
        """Fail unless exactly one element matches and comes into view."""
        expect(self._locator, description).to_be_visible()

    def should_have_count(self, count: int, description: str) -> None:
        """Fail unless this many elements come to match."""
        expect(self._locator, description).to_have_count(count)


class BrowserPage:
    """One browser tab."""

    def __init__(self, page: Page) -> None:
        self._page = page

    def open(self, path: str) -> None:
        """Go to a path of the site under test."""
        self._page.goto(path)

    def by_test_id(self, test_id: str | Pattern[str]) -> Element:
        """Find elements by their test ID."""
        return Element(self._page.get_by_test_id(test_id))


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

    def expect_response(self, url: str) -> AbstractContextManager[AwaitedResponse]:
        """Wait for a matching response to whatever happens inside the ``with`` block."""
        return self._page.expect_response(url)
