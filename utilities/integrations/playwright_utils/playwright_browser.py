"""Playwright integration: a browser page, its elements and its network traffic.

These classes offer only what the project uses. Add a method here when a page
object or a test needs more of Playwright.
"""

from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from re import Pattern
from typing import ClassVar, NoReturn, Self

from playwright.sync_api import Error, Locator, Page, expect

from resources.messages import Failure, Step
from resources.names import HIDDEN_VALUE
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.json import Json
from utilities.types.request import AwaitedRequest
from utilities.types.response import AwaitedResponse

# Lets code outside this folder name Playwright's error without importing Playwright.
BrowserError = Error


class PrivateErrors:
    """Does something in the browser, and keeps what was typed there out of the error.

    The shorter error is raised outside ``except``, or the original would be printed too.
    """

    _snapshot = "Aria snapshot:"
    # Every secret entered so far, in case Playwright shows one in another place.
    _entered: ClassVar[set[str]] = set()

    @classmethod
    def enter(cls, action: Callable[[str], None], secret: str) -> None:
        """Enter a secret text. Playwright quotes it in its call log, after the first line."""
        cls._entered.add(secret)
        try:
            action(secret)
        except Error as error:
            reason = error.message.partition("\n")[0]
        else:
            return
        cls._fail(reason)

    @staticmethod
    def _fail(reason: str) -> NoReturn:
        """Raise apart from the secret: pytest prints the arguments of the failing function."""
        raise RuntimeError(Failure.HIDDEN_INPUT.format(reason=reason))

    @classmethod
    def verify(cls, check: Callable[[], None]) -> None:
        """Run a check. Playwright ends its error with the page, including filled passwords."""
        try:
            check()
        except AssertionError as error:
            message = str(error).partition(cls._snapshot)[0].rstrip()
            for secret in cls._entered:
                message = message.replace(secret, HIDDEN_VALUE)
        else:
            return
        raise AssertionError(message)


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

    def fill_secret(self, text: str) -> None:
        """Replace the text of a field, and keep it out of the error if that fails."""
        PrivateErrors.enter(self._locator.fill, text)

    def click(self) -> None:
        """Click the element once it is ready."""
        self._locator.click()

    def wait_for(self) -> None:
        """Wait until the element is visible."""
        self._locator.wait_for()

    @property
    def text(self) -> str:
        """The text shown right now, for messages that soon disappear."""
        return self._locator.inner_text()

    def should_contain_text(self, text: str, description: str) -> None:
        """Fail unless the text comes to include this text."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_contain_text(text))

    def should_have_texts(self, texts: Sequence[str], description: str) -> None:
        """Fail unless the elements come to have exactly these texts, in order."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_have_text(texts))

    def should_be_visible(self, description: str) -> None:
        """Fail unless exactly one element matches and comes into view."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_be_visible())

    def should_have_count(self, count: int, description: str) -> None:
        """Fail unless this many elements come to match."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_have_count(count))

    def should_be_focused(self, description: str) -> None:
        """Fail unless the element comes to have the keyboard focus."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_be_focused())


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

    def by_css(self, selector: str) -> Element:
        """Find elements by CSS, for the few that have no test ID or role of their own."""
        return Element(self._page.locator(selector))

    def press(self, key: str) -> None:
        """Press a key, wherever the focus is."""
        self._page.keyboard.press(key)

    def store(self, key: str, value: str) -> None:
        """Save a value in the local storage of the open site."""
        self._page.evaluate("([key, value]) => localStorage.setItem(key, value)", [key, value])

    def has_stored(self, key: str) -> bool:
        """Return whether local storage has a value, without revealing it."""
        return bool(self._page.evaluate("key => localStorage.getItem(key) !== null", key))

    def should_be_at(self, path: str, description: str) -> None:
        """Fail unless the tab comes to show this path of the site under test."""
        PrivateErrors.verify(lambda: expect(self._page, description).to_have_url(path))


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

    def expect_request(self, url: str) -> AbstractContextManager[AwaitedRequest]:
        """Wait for a matching request from whatever happens inside the ``with`` block."""
        return self._page.expect_request(url)
