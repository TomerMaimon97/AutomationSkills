"""Verifies elements of a page."""

from collections.abc import Sequence
from typing import Self

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


class ElementVerifier:
    """Verifies elements of a page, and waits for them to become as expected.

    Example:
        Verify.element(home_page.product_names, Check.PRODUCT_NAMES).has_count(0)
    """

    def __init__(self, element: Element, description: str) -> None:
        self._element = element
        self._description = description

    def contains_text(self, text: str) -> Self:
        """Verify that the element's text includes this text."""
        with AllureReport.step(
            Step.TEXT_CONTAINED.format(description=self._description, text=text)
        ):
            self._element.should_contain_text(text, self._description)
        return self

    def has_texts(self, texts: Sequence[str]) -> Self:
        """Verify the full text of every element, in order."""
        with AllureReport.step(Step.TEXTS.format(description=self._description, texts=texts)):
            self._element.should_have_texts(texts, self._description)
        return self

    def has_value(self, value: str) -> Self:
        """Verify the text in a field. The report shows it, so never check a secret."""
        with AllureReport.step(Step.VALUE.format(description=self._description, value=value)):
            self._element.should_have_value(value, self._description)
        return self

    def is_enabled(self) -> Self:
        """Verify that the element can be used."""
        with AllureReport.step(Step.ENABLED.format(description=self._description)):
            self._element.should_be_enabled(self._description, enabled=True)
        return self

    def is_disabled(self) -> Self:
        """Verify that the element cannot be used."""
        with AllureReport.step(Step.DISABLED.format(description=self._description)):
            self._element.should_be_enabled(self._description, enabled=False)
        return self

    def is_visible(self) -> Self:
        """Verify that exactly one element matches and can be seen."""
        with AllureReport.step(Step.VISIBLE.format(description=self._description)):
            self._element.should_be_visible(self._description)
        return self

    def has_count(self, count: int) -> Self:
        """Verify how many elements match."""
        with AllureReport.step(Step.COUNT.format(description=self._description, count=count)):
            self._element.should_have_count(count, self._description)
        return self

    def is_focused(self) -> Self:
        """Verify that the keyboard focus is on the element."""
        with AllureReport.step(Step.FOCUSED.format(description=self._description)):
            self._element.should_be_focused(self._description)
        return self
