"""Playwright integration: elements of a page.

Add a method here when a page object or a test needs more of Playwright.
"""

from collections.abc import Sequence
from re import Pattern
from typing import Self

from playwright.sync_api import Locator, expect

from utilities.integrations.playwright_utils.playwright_errors import PrivateErrors
from utilities.types.upload import Upload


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

    def nth(self, index: int) -> Self:
        """One of the matching elements, counted from 0."""
        return type(self)(self._locator.nth(index))

    def by_test_id(self, test_id: str) -> Self:
        """Find elements inside this one by their test ID."""
        return type(self)(self._locator.get_by_test_id(test_id))

    def by_css(self, selector: str) -> Self:
        """Find elements inside this one by CSS, for the few without a test ID."""
        return type(self)(self._locator.locator(selector))

    def fill(self, text: str) -> None:
        """Replace the text of a field."""
        self._locator.fill(text)

    def fill_secret(self, text: str) -> None:
        """Replace the text of a field, and keep it out of the error if that fails."""
        PrivateErrors.fill(self._locator, text)

    def type(self, text: str, pause: int) -> None:
        """Enter text key by key, as a person does, with a pause in milliseconds."""
        self._locator.press_sequentially(text, delay=pause)

    def focus(self) -> None:
        """Move the keyboard focus to the element."""
        self._locator.focus()

    def press(self, key: str) -> None:
        """Move the keyboard focus to the element, and press a key there."""
        self._locator.press(key)

    def click(self) -> None:
        """Click the element once it is ready."""
        self._locator.click()

    def select(self, value: str) -> None:
        """Choose an option of a drop-down list by its value."""
        self._locator.select_option(value)

    def choose_file(self, file: Upload) -> None:
        """Choose a file in a file field. It exists only in memory."""
        self._locator.set_input_files(
            {"name": file.name, "mimeType": file.media_type, "buffer": file.content}
        )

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
        """The texts of all matching elements right now, without waiting for any."""
        return self._locator.all_inner_texts()

    @property
    def values(self) -> list[str]:
        """What all matching fields hold right now, without waiting for any."""
        return [field.input_value() for field in self._locator.all()]

    def attributes(self, name: str) -> list[str]:
        """Return an attribute of all matching elements right now. A missing one is empty."""
        return [item.get_attribute(name) or "" for item in self._locator.all()]

    @property
    def is_enabled(self) -> bool:
        """Whether the element can be used right now."""
        return self._locator.is_enabled()

    def should_contain_text(self, text: str, description: str) -> None:
        """Fail unless the text comes to include this text."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_contain_text(text)

    def should_have_texts(self, texts: Sequence[str], description: str) -> None:
        """Fail unless the elements come to have exactly these texts, in order."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_have_text(texts)

    def should_have_value(self, value: str, description: str) -> None:
        """Fail unless the field comes to hold exactly this."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_have_value(value)

    def should_be_enabled(self, description: str, *, enabled: bool) -> None:
        """Fail unless the element comes to be usable, or not."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_be_enabled(enabled=enabled)

    def should_be_visible(self, description: str) -> None:
        """Fail unless exactly one element matches and comes into view."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_be_visible()

    def should_have_count(self, count: int, description: str) -> None:
        """Fail unless this many elements come to match."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_have_count(count)

    def should_be_focused(self, description: str) -> None:
        """Fail unless the element comes to have the keyboard focus."""
        with PrivateErrors.hidden():
            expect(self._locator, description).to_be_focused()
