"""What every page object has in common."""

from dataclasses import dataclass
from typing import ClassVar

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_browser import BrowserPage


@dataclass(slots=True)
class BasePage:
    """A page of a site under test. Subclasses set the path and their locators."""

    path: ClassVar[str] = "/"
    page: BrowserPage

    def open(self) -> None:
        """Open the page on the chosen environment."""
        with AllureReport.step(Step.OPEN_PAGE.format(path=self.path)):
            self.page.open(self.path)
