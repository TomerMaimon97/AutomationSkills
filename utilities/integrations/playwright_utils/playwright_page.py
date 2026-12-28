"""Playwright integration: a browser tab."""

from re import Pattern

from playwright.sync_api import Page, expect

from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_errors import PrivateErrors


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
