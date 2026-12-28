"""Playwright integration: elements of a page.

Add a method here when a page object or a test needs more of Playwright.
"""

from collections.abc import Sequence
from re import Pattern
from typing import Self

from playwright.sync_api import Locator, expect

from utilities.integrations.playwright_utils.playwright_errors import PrivateErrors


class Element:
    """One or more elements of a page, looked up again each time they are used.

    The ``should`` methods wait and retry. Tests call them through ``Verify.element``.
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

    def type(self, text: str, pause: int) -> None:
        """Enter text key by key, as a person does, with a pause in milliseconds."""
        self._locator.press_sequentially(text, delay=pause)

    def click(self) -> None:
        """Click the element once it is ready."""
        self._locator.click()

    def select(self, value: str) -> None:
        """Choose an option of a drop-down list by its value."""
        self._locator.select_option(value)

    def double_click(self) -> None:
        """Click the element twice, as fast as a person who doubts the first click."""
        self._locator.dblclick()

    def wait_for(self) -> None:
        """Wait until the element is visible."""
        self._locator.wait_for()

    @property
    def text(self) -> str:
        """The text shown right now, for messages that soon disappear."""
        return self._locator.inner_text()

    @property
    def texts(self) -> list[str]:
        """The texts of all matching elements right now. Wait for the first one before."""
        return self._locator.all_inner_texts()

    def should_contain_text(self, text: str, description: str) -> None:
        """Fail unless the text comes to include this text."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_contain_text(text))

    def should_have_texts(self, texts: Sequence[str], description: str) -> None:
        """Fail unless the elements come to have exactly these texts, in order."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_have_text(texts))

    def should_have_value(self, value: str, description: str) -> None:
        """Fail unless the field comes to hold exactly this text."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_have_value(value))

    def should_be_visible(self, description: str) -> None:
        """Fail unless exactly one element matches and comes into view."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_be_visible())

    def should_have_count(self, count: int, description: str) -> None:
        """Fail unless this many elements come to match."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_have_count(count))

    def should_be_focused(self, description: str) -> None:
        """Fail unless the element comes to have the keyboard focus."""
        PrivateErrors.verify(lambda: expect(self._locator, description).to_be_focused())
