"""What the pages of one record have in common."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RecordPage(BasePage):
    """One record with its history. Subclasses set the path of their list."""

    title: Element = field(init=False)
    texts: Element = field(init=False)
    versions: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_role("heading", level=1)
        self.texts = self.page.by_css("p.written")
        self.versions = self.page.by_role("listitem")

    def open_record(self, record_id: str) -> None:
        """Open the page of one record."""
        path = f"{self.path}/{record_id}"
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)
