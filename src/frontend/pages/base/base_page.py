"""What every page object has in common."""

from dataclasses import dataclass
from typing import ClassVar

import allure
from playwright.sync_api import Page

from resources.messages import Step


@dataclass(slots=True)
class BasePage:
    """A page of a site under test. Subclasses set the path and their locators."""

    path: ClassVar[str] = "/"
    page: Page

    def open(self) -> None:
        """Open the page on the chosen environment."""
        with allure.step(Step.OPEN_PAGE.format(path=self.path)):
            self.page.goto(self.path)
