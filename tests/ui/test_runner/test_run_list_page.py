"""UI tests of the list of test runs.

Not planned here: a failing server and the number of pages, which use the same code as the
list of test cases.
"""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.runs_page import (
    OTHER_ENVIRONMENT,
    OWN_ENVIRONMENT,
)
from src.backend.types.test_runner.runs_page import StoredRun
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0419")
def test_run_filters_are_kept_in_the_address(
    runner: TestRunnerManager, stored_run: StoredRun
) -> None:
    """The filter for the environment narrows the runs, and is still there after a reload.

    Flow: choose another environment, choose the run's own, then reload the page.
    """
    run = runner.ui.run_list.run(stored_run.id)
    runner.ui.run_list.open()
    Verify.element(run, Check.LISTED).is_visible()

    runner.ui.run_list.choose_environment(OTHER_ENVIRONMENT)
    Verify.element(run, Check.LISTED).has_count(0)

    runner.ui.run_list.choose_environment(OWN_ENVIRONMENT)
    Verify.element(run, Check.LISTED).is_visible()

    runner.ui.page.reload()

    Verify.element(runner.ui.run_list.environment, Check.FILTER).contains_text(OWN_ENVIRONMENT)
    Verify.element(run, Check.LISTED).is_visible()
