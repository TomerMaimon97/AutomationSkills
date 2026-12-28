"""What the lists of Test Runner have in common."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RecordListPage(BasePage):
    """A list of records, with a search and filters. Subclasses set the path."""

    search_box: Element = field(init=False)
    archived_only: Element = field(init=False)
    titles: Element = field(init=False)
    nothing_matches: Element = field(init=False)
    error: Element = field(init=False)
    try_again: Element = field(init=False)

    def __post_init__(self) -> None:
        self.search_box = self.page.by_role("searchbox", "Search by ID or title")
        self.archived_only = self.page.by_role("checkbox", "Archived only")
        self.titles = self.page.by_css("tbody td:nth-child(2) a")
        self.nothing_matches = self.page.by_role("heading", "Nothing matches")
        self.error = self.page.by_role("alert")
        self.try_again = self.page.by_role("button", "Try again")

    def search(self, text: str) -> None:
        """Show only the records with this text."""
        with AllureReport.step(Step.FIND_RECORD.format(text=text)):
            self.search_box.fill(text)

    def choose(self, name: str, option: str) -> None:
        """Set one of the filters."""
        with AllureReport.step(Step.CHOOSE_FILTER.format(name=name, option=option)):
            self.page.by_role("combobox", name).click()
            self.page.by_role("option", option, exact=True).click()
