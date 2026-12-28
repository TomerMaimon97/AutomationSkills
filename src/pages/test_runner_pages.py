"""The one way for tests to reach the Test Runner pages."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.pages.test_runner.assistant_page import AssistantPage
from src.pages.test_runner.bug_form_page import BugFormPage
from src.pages.test_runner.bug_list_page import BugListPage
from src.pages.test_runner.bug_page import BugPage
from src.pages.test_runner.case_form_page import CaseFormPage
from src.pages.test_runner.case_list_page import CaseListPage
from src.pages.test_runner.case_page import CasePage
from src.pages.test_runner.dashboard_page import DashboardPage
from src.pages.test_runner.run_list_page import RunListPage
from src.pages.test_runner.run_page import RunPage
from src.pages.test_runner.sign_in_page import SignInPage
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class TestRunnerPages:
    """Constructs the pages of Test Runner, which share one browser tab. None is opened yet."""

    # Its name would otherwise make pytest look for tests in it.
    __test__: ClassVar[bool] = False
    page: BrowserPage
    sign_in: SignInPage = field(init=False)
    dashboard: DashboardPage = field(init=False)
    case_list: CaseListPage = field(init=False)
    case: CasePage = field(init=False)
    case_form: CaseFormPage = field(init=False)
    bug_list: BugListPage = field(init=False)
    bug: BugPage = field(init=False)
    bug_form: BugFormPage = field(init=False)
    run_list: RunListPage = field(init=False)
    run: RunPage = field(init=False)
    assistant: AssistantPage = field(init=False)

    def __post_init__(self) -> None:
        self.sign_in = SignInPage(self.page)
        self.dashboard = DashboardPage(self.page)
        self.case_list = CaseListPage(self.page)
        self.case = CasePage(self.page)
        self.case_form = CaseFormPage(self.page)
        self.bug_list = BugListPage(self.page)
        self.bug = BugPage(self.page)
        self.bug_form = BugFormPage(self.page)
        self.run_list = RunListPage(self.page)
        self.run = RunPage(self.page)
        self.assistant = AssistantPage(self.page)
