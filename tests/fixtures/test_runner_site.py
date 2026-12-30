"""Fixtures for tests of the running Test Runner website."""

import pytest

from resources.names import SiteName, UrlPattern
from resources.test_data.test_runner.assistant_page import WITH_AI
from resources.test_data.test_runner.bugs_page import BugFactory
from resources.test_data.test_runner.cases_page import CaseFactory
from resources.test_data.test_runner.runs_page import RunFactory
from src.backend.pages.test_runner.test_runner_manager import TestRunnerApiManager
from src.backend.types.record import OwnerToken, StoredRecord
from src.backend.types.test_runner.runs_page import StoredRun
from src.shared.types.environment import Environment
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.fixture(scope="session")
def runner_api(api: ApiClient) -> TestRunnerApiManager:
    """Return the pages of Test Runner's API. Tests use ``runner.api``."""
    return TestRunnerApiManager(api)


@pytest.fixture
def runner(request: pytest.FixtureRequest) -> TestRunnerManager:
    """Return everything of the running Test Runner."""
    return TestRunnerManager(request)


@pytest.fixture
def owner(runner_api: TestRunnerApiManager) -> OwnerToken:
    """Return a token of the local site's owner."""
    return Verify.response(runner_api.sign_in.sign_in()).has_status(200).fits(OwnerToken)


@pytest.fixture
def stored_case(runner_api: TestRunnerApiManager, owner: OwnerToken) -> StoredRecord:
    """Store a test case that only this test uses."""
    answer = runner_api.cases.create(CaseFactory().build(), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRecord)


@pytest.fixture
def stored_bug(runner_api: TestRunnerApiManager, owner: OwnerToken) -> StoredRecord:
    """Store a bug that only this test uses."""
    answer = runner_api.bugs.create(BugFactory().build(), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRecord)


@pytest.fixture
def stored_run(
    runner_api: TestRunnerApiManager, owner: OwnerToken, stored_case: StoredRecord
) -> StoredRun:
    """Store a run whose failed test belongs to the test's own case."""
    answer = runner_api.runs.add(RunFactory().build(stored_case.id), owner.token)
    return Verify.response(answer).has_status(201).fits(StoredRun)


@pytest.fixture
def made_up_ai(network: BrowserNetwork) -> None:
    """Let the site think that its server has an AI. Tests make up the answers."""
    network.mock_json(UrlPattern.SETTINGS, WITH_AI)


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
