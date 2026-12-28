"""Fixtures for tests of the running Test Runner website."""

import pytest

from resources.names import SiteName, UrlPattern
from resources.test_data.test_runner.assistant_page import SIGN_IN_WITH_AI
from resources.test_data.test_runner.bugs_page import BugFactory
from resources.test_data.test_runner.cases_page import CaseFactory
from resources.test_data.test_runner.runs_page import RunFactory
from src.backend.pages.test_runner.bugs_page import BugsPage
from src.backend.pages.test_runner.cases_page import CasesPage
from src.backend.pages.test_runner.runs_page import RunsPage
from src.backend.pages.test_runner.sign_in_page import SignInPage as SignInApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner.assistant_page import AssistantPage
from src.pages.test_runner.bug_form_page import BugFormPage
from src.pages.test_runner.bug_list_page import BugListPage
from src.pages.test_runner.bug_page import BugPage
from src.pages.test_runner.case_form_page import CaseFormPage
from src.pages.test_runner.case_list_page import CaseListPage
from src.pages.test_runner.case_page import CasePage
from src.pages.test_runner.run_list_page import RunListPage
from src.pages.test_runner.run_page import RunPage
from src.pages.test_runner.sign_in_page import SignInPage
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage
from utilities.verifications.verify import Verify


@pytest.fixture
def owner(api: ApiClient) -> OwnerToken:
    """Return a token of the local site's owner."""
    return Verify.response(SignInApi(api).sign_in()).has_status(200).fits(OwnerToken)


@pytest.fixture
def cases_page(api: ApiClient) -> CasesPage:
    """Return the API's page of test cases."""
    return CasesPage(api)


@pytest.fixture
def bugs_page(api: ApiClient) -> BugsPage:
    """Return the API's page of bugs."""
    return BugsPage(api)


@pytest.fixture
def stored_case(cases_page: CasesPage, owner: OwnerToken) -> StoredRecord:
    """Store a test case that only this test uses."""
    answer = cases_page.create(CaseFactory().build(), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRecord)


@pytest.fixture
def stored_bug(bugs_page: BugsPage, owner: OwnerToken) -> StoredRecord:
    """Store a bug that only this test uses."""
    answer = bugs_page.create(BugFactory().build(), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRecord)


@pytest.fixture
def owner_tab(browser_page: BrowserPage) -> BrowserPage:
    """Return the test's browser tab, signed in as the owner."""
    SignInPage(browser_page).sign_in()
    return browser_page


@pytest.fixture
def case_list_page(browser_page: BrowserPage) -> CaseListPage:
    """Return the list of test cases, not opened yet."""
    return CaseListPage(browser_page)


@pytest.fixture
def case_page(browser_page: BrowserPage) -> CasePage:
    """Return the page of a test case, not opened yet."""
    return CasePage(browser_page)


@pytest.fixture
def case_form_page(browser_page: BrowserPage) -> CaseFormPage:
    """Return the form of a test case, not opened yet."""
    return CaseFormPage(browser_page)


@pytest.fixture
def bug_list_page(browser_page: BrowserPage) -> BugListPage:
    """Return the list of bugs, not opened yet."""
    return BugListPage(browser_page)


@pytest.fixture
def bug_page(browser_page: BrowserPage) -> BugPage:
    """Return the page of a bug, not opened yet."""
    return BugPage(browser_page)


@pytest.fixture
def bug_form_page(browser_page: BrowserPage) -> BugFormPage:
    """Return the form of a bug, not opened yet."""
    return BugFormPage(browser_page)


@pytest.fixture
def runs_page(api: ApiClient) -> RunsPage:
    """Return the API's page of test runs."""
    return RunsPage(api)


@pytest.fixture
def stored_run(runs_page: RunsPage, owner: OwnerToken, stored_case: StoredRecord) -> StoredRun:
    """Store a run whose failed test belongs to the test's own case."""
    answer = runs_page.add(RunFactory().build(stored_case.id), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRun)


@pytest.fixture
def run_list_page(browser_page: BrowserPage) -> RunListPage:
    """Return the list of test runs, not opened yet."""
    return RunListPage(browser_page)


@pytest.fixture
def run_page(browser_page: BrowserPage) -> RunPage:
    """Return the page of a test run, not opened yet."""
    return RunPage(browser_page)


@pytest.fixture
def made_up_ai(network: BrowserNetwork) -> None:
    """Let the site think that its server has an AI. Tests make up the answers."""
    network.mock_json(UrlPattern.SIGN_IN, SIGN_IN_WITH_AI)


@pytest.fixture
def assistant_page(browser_page: BrowserPage) -> AssistantPage:
    """Return the AI assistant, not opened yet."""
    return AssistantPage(browser_page)


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, object], environment: Environment
) -> dict[str, object]:
    """Ask Test Runner for less motion, as a visitor can.

    Playwright scrolls when a menu still moves, and then clicks beside it.
    """
    if environment.site != SiteName.TEST_RUNNER:
        return browser_context_args
    return {**browser_context_args, "reduced_motion": "reduce"}
