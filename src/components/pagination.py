"""The page buttons below a Toolshop product list."""

import re
from dataclasses import dataclass, field

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class Pagination:
    """Previous, one button per page, and Next. A list of one page has none of them.

    A disabled button is a link in a disabled list item, so Playwright would call it enabled.
    """

    page: BrowserPage
    buttons: Element = field(init=False)
    current: Element = field(init=False)
    previous: Element = field(init=False)
    next: Element = field(init=False)
    disabled_previous: Element = field(init=False)
    disabled_next: Element = field(init=False)

    def __post_init__(self) -> None:
        self.buttons = self.page.by_css(".pagination .page-item")
        self.current = self.page.by_css(".pagination .page-item.active")
        self.previous = self.page.by_test_id("pagination-prev")
        self.next = self.page.by_test_id("pagination-next")
        disabled = self.page.by_css(".pagination .page-item.disabled")
        self.disabled_previous = disabled.by_test_id("pagination-prev")
        self.disabled_next = disabled.by_test_id("pagination-next")

    def open(self, number: int) -> None:
        """Go to a page by its number."""
        button = self.buttons.filter(has_text=re.compile(rf"^\s*{number}\s*$"))
        with AllureReport.step(Step.OPEN_LIST_PAGE.format(number=number)):
            button.by_css(".page-link").click()
