"""The one way for tests to reach the pages of the Test Runner API."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.backend.pages.test_runner.bugs_page import BugsPage
from src.backend.pages.test_runner.cases_page import CasesPage
from src.backend.pages.test_runner.runs_page import RunsPage
from src.backend.pages.test_runner.sign_in_page import SignInPage
from utilities.integrations.playwright_utils.playwright_api import ApiClient


@dataclass(slots=True)
class TestRunnerApiManager:
    """Constructs the pages of Test Runner's API, which share one client."""

    # Its name would otherwise make pytest look for tests in it.
    __test__: ClassVar[bool] = False
    api: ApiClient
    sign_in: SignInPage = field(init=False)
    cases: CasesPage = field(init=False)
    bugs: BugsPage = field(init=False)
    runs: RunsPage = field(init=False)

    def __post_init__(self) -> None:
        self.sign_in = SignInPage(self.api)
        self.cases = CasesPage(self.api)
        self.bugs = BugsPage(self.api)
        self.runs = RunsPage(self.api)
