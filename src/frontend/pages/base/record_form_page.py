"""What the forms of Test Runner have in common."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RecordFormPage(BasePage):
    """The form of a new or an existing record. Subclasses set the path."""

    title: Element = field(init=False)
    page_name: Element = field(init=False)
    test_cases: Element = field(init=False)
    submit: Element = field(init=False)
    error: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_role("textbox", "Title")
        self.page_name = self.page.by_role("textbox", "Page")
        self.test_cases = self.page.by_role("textbox", "Test cases")
        self.submit = self.page.by_role("button", "Save")
        self.error = self.page.by_role("alert")

    def save(self, title: str, page_name: str | None = None, test_case: str | None = None) -> None:
        """Fill in what is given, and save."""
        with AllureReport.step(Step.SAVE_RECORD):
            self.title.fill(title)
            if page_name is not None:
                self.page_name.fill(page_name)
            if test_case is not None:
                self.test_cases.fill(test_case)
            self.submit.click()
