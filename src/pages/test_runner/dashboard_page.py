"""The dashboard, which is the home page of Test Runner."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class DashboardPage(BasePage):
    """The figures, and the switches for the site and the colours that other pages share."""

    cases: Element = field(init=False)
    automated: Element = field(init=False)
    open_bugs: Element = field(init=False)
    names: Element = field(init=False)
    runs: Element = field(init=False)
    cases_link: Element = field(init=False)
    site_switch: Element = field(init=False)
    use_dark: Element = field(init=False)
    use_light: Element = field(init=False)
    dark_page: Element = field(init=False)

    def __post_init__(self) -> None:
        figures = self.page.by_css("dd.figure")
        self.cases = figures.nth(0)
        self.automated = figures.nth(1)
        self.open_bugs = figures.nth(2)
        self.names = self.page.by_css("li.coverage > a")
        self.runs = self.page.by_role("heading", "Latest runs")
        self.cases_link = self.page.by_css("nav a[href^='/cases']")
        self.site_switch = self.page.by_role("combobox", "Website")
        self.use_dark = self.page.by_role("button", "Use dark colours")
        self.use_light = self.page.by_role("button", "Use light colours")
        self.dark_page = self.page.by_css("html[data-theme='dark']")

    def choose_site(self, site: str) -> None:
        """Show one site, or all of them, with the switch in the header."""
        with AllureReport.step(Step.CHOOSE_SITE.format(site=site)):
            self.site_switch.click()
            self.page.by_role("option", site, exact=True).click()

    def go_dark(self) -> None:
        """Change to dark colours."""
        with AllureReport.step(Step.CHOOSE_COLOURS.format(mode="dark")):
            self.use_dark.click()
