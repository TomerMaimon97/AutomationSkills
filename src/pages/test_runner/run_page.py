"""The page of one test run."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RunPage(BasePage):
    """One run with the result of every test."""

    path: ClassVar[str] = "/runs"
    tests: Element = field(init=False)
    errors: Element = field(init=False)
    cases: Element = field(init=False)
    bugs: Element = field(init=False)

    def __post_init__(self) -> None:
        self.tests = self.page.by_role("heading", level=3)
        self.errors = self.page.by_css("pre.error")
        self.cases = self.page.by_css("a[href^='/cases/']")
        self.bugs = self.page.by_css("a[href^='/bugs/']")

    def open_run(self, run_id: int) -> None:
        """Open the page of one run."""
        path = f"{self.path}/{run_id}"
        with AllureReport.step(Step.OPEN_PAGE.format(path=path)):
            self.page.open(path)
