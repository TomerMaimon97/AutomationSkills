"""UI tests of the page of one test run."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import MARKUP
from resources.test_data.test_runner.runs_page import (
    ERROR,
    FAILED_TITLE,
    KNOWN_BUG,
    TITLES,
    RunFactory,
)
from src.backend.types.record import OwnerToken, StoredRecord
from src.backend.types.test_runner.runs_page import StoredRun
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0413")
def test_a_run_shows_its_failures_first(
    runner: TestRunnerManager, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    """A run lists its failures first, with their error, test case and known bug."""
    runner.ui.run.open_run(stored_run.id)

    Verify.element(runner.ui.run.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(runner.ui.run.errors, Check.ERROR).has_texts([ERROR])
    Verify.element(runner.ui.run.cases, Check.LINKED_CASES).has_texts([stored_case.id])
    Verify.element(runner.ui.run.bugs, Check.LINKED_BUGS).has_texts([KNOWN_BUG])


@pytest.mark.testcase("TC-0425")
def test_a_case_shows_its_latest_results(
    runner: TestRunnerManager, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    """The page of a test case shows its latest result, which links to the run."""
    runner.ui.case.open_record(stored_case.id)
    Verify.element(runner.ui.case.runs, Check.LISTED).has_count(1)

    runner.ui.case.runs.click()

    Verify.element(runner.ui.run.tests.first, Check.LISTED).contains_text(FAILED_TITLE)
    Verify.value(runner.ui.page.path, Check.ADDRESS).equals(f"{runner.ui.run.path}/{stored_run.id}")


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0432")
def test_markup_in_an_error_is_shown_as_text(runner: TestRunnerManager, owner: OwnerToken) -> None:
    """Markup in an error is shown as text, and the browser does not run it."""
    answer = runner.api.runs.add(RunFactory().build(error=MARKUP), owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRun)

    runner.ui.run.open_run(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner.ui.run.errors, Check.ERROR).has_texts([MARKUP])
