"""Playwright integration: a browser tab."""

import re
from re import Pattern
from urllib.parse import urlsplit

from playwright.sync_api import Page, expect

from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_errors import PrivateErrors
from utilities.types.role import Role


class BrowserPage:
    """One browser tab."""

    def __init__(self, page: Page) -> None:
        self._page = page

    def open(self, path: str) -> None:
        """Go to a path of the site under test."""
        self._page.goto(path)

    def reload(self) -> None:
        """Load the open page again."""
        self._page.reload()

    @property
    def path(self) -> str:
        """The path that the tab shows right now."""
        return urlsplit(self._page.url).path

    def by_role(
        self, role: Role, name: str | None = None, *, exact: bool = False, level: int | None = None
    ) -> Element:
        """Find elements by their role, and by the name that a screen reader reads out."""
        return Element(self._page.get_by_role(role, name=name, exact=exact, level=level))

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

    def store_for_tab(self, key: str, value: str) -> None:
        """Save a value in the session storage of the open site, which only this tab has."""
        self._page.evaluate("([key, value]) => sessionStorage.setItem(key, value)", [key, value])

    def stored_for_tab(self, key: str) -> str | None:
        """Return a value from session storage. Never use this for a secret."""
        value: str | None = self._page.evaluate("key => sessionStorage.getItem(key)", key)
        return value

    def has_stored(self, key: str) -> bool:
        """Return whether local storage has a value, without revealing it."""
        return bool(self._page.evaluate("key => localStorage.getItem(key) !== null", key))

    def should_be_at(self, path: str, description: str) -> None:
        """Fail unless the tab comes to show this path of the site under test."""
        with PrivateErrors.hidden():
            expect(self._page, description).to_have_url(path)

    def should_have_title_with(self, text: str, description: str) -> None:
        """Fail unless the browser title comes to include this text."""
        title = re.compile(re.escape(text))
        with PrivateErrors.hidden():
            expect(self._page, description).to_have_title(title)
