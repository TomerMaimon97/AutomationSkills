"""The list of test runs."""

from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class RunListPage(BasePage):
    """Every finished run, newest first."""

    path: ClassVar[str] = "/runs"
    environment: Element = field(init=False)

    def __post_init__(self) -> None:
        self.environment = self.page.by_role("combobox", "Environment")

    def run(self, run_id: int) -> Element:
        """Return the link to one run."""
        return self.page.by_css(f"tbody a[href='/runs/{run_id}']")

    def choose_environment(self, option: str) -> None:
        """Show only the runs on one environment."""
        with AllureReport.step(Step.CHOOSE_ENVIRONMENT.format(option=option)):
            self.environment.click()
            self.page.by_role("option", option, exact=True).click()
