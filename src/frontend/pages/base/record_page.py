"""What the pages of one record have in common."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RecordPage(BasePage):
    """One record with its history. Subclasses set the path of their list."""

    title: Element = field(init=False)
    texts: Element = field(init=False)
    edit: Element = field(init=False)
    archive: Element = field(init=False)
    bring_back: Element = field(init=False)
    restore_buttons: Element = field(init=False)
    versions: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_role("heading", level=1)
        self.texts = self.page.by_css("p.written")
        self.edit = self.page.by_role("link", "Edit", exact=True)
        self.archive = self.page.by_role("button", "Archive", exact=True)
        self.bring_back = self.page.by_role("button", "Bring back")
        self.restore_buttons = self.page.by_role("button", "Restore version")
        self.versions = self.page.by_role("listitem")

    @property
    def record_id(self) -> str:
        """The ID in the address."""
        return self.page.path.rpartition("/")[2]

    def open_record(self, record_id: str) -> None:
        """Open the page of one record."""
        path = f"{self.path}/{record_id}"
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)

    def restore(self, version: int) -> None:
        """Bring back an old version."""
        self.page.by_role("button", f"Restore version {version}", exact=True).click()
