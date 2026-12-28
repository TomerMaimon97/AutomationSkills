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
from src.pages.test_runner.run_list_page import RunListPage
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0419")
@pytest.mark.requirement("RUNS-08")
def test_run_filters_are_kept_in_the_address(
    run_list_page: RunListPage, stored_run: StoredRun
) -> None:
    run = run_list_page.run(stored_run.id)
    run_list_page.open()
    Verify.element(run, Check.LISTED).is_visible()

    run_list_page.choose_environment(OTHER_ENVIRONMENT)
    Verify.element(run, Check.LISTED).has_count(0)
    run_list_page.choose_environment(OWN_ENVIRONMENT)
    Verify.element(run, Check.LISTED).is_visible()

    run_list_page.page.reload()

    Verify.element(run_list_page.environment, Check.FILTER).contains_text(OWN_ENVIRONMENT)
    Verify.element(run, Check.LISTED).is_visible()
