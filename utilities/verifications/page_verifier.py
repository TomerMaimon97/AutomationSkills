"""Verifies where a browser tab is."""

from typing import Self

from resources.messages import Check, Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


class PageVerifier:
    """Verifies where a browser tab is, and waits for it to get there.

    Example:
        Verify.page(account_page.page).is_at(LoginPage.path)
    """

    def __init__(self, page: BrowserPage) -> None:
        self._page = page

    def is_at(self, path: str) -> Self:
        """Verify that the tab shows this path of the site under test."""
        with AllureReport.step(Step.EQUAL.format(description=Check.PATH, expected=path)):
            self._page.should_be_at(path, Check.PATH)
        return self

    def has_title_with(self, text: str) -> Self:
        """Verify that the browser title includes this text."""
        step = Step.TEXT_CONTAINED.format(description=Check.PAGE_TITLE, text=text)
        with AllureReport.step(step):
            self._page.should_have_title_with(text, Check.PAGE_TITLE)
        return self
