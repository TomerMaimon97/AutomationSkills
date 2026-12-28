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
from src.backend.pages.test_runner.runs_page import RunsPage
from src.backend.types.record import OwnerToken, StoredRecord
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner.case_page import CasePage
from src.pages.test_runner.run_page import RunPage
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0413")
@pytest.mark.requirement("RUNS-01", "RUNS-02")
def test_a_run_shows_its_failures_first(
    run_page: RunPage, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    run_page.open_run(stored_run.id)

    Verify.element(run_page.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(run_page.errors, Check.ERROR).has_texts([ERROR])
    Verify.element(run_page.cases, Check.LINKED_CASES).has_texts([stored_case.id])
    Verify.element(run_page.bugs, Check.LINKED_BUGS).has_texts([KNOWN_BUG])


@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0425")
@pytest.mark.requirement("RUNS-03")
def test_a_case_shows_its_latest_results(
    case_page: CasePage, run_page: RunPage, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    case_page.open_record(stored_case.id)
    Verify.element(case_page.runs, Check.LISTED).has_count(1)

    case_page.runs.click()

    Verify.element(run_page.tests.first, Check.LISTED).contains_text(FAILED_TITLE)
    Verify.value(run_page.page.path, Check.ADDRESS).equals(f"{run_page.path}/{stored_run.id}")


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0432")
@pytest.mark.requirement("RUNS-06")
def test_markup_in_an_error_is_shown_as_text(
    runs_page: RunsPage, owner: OwnerToken, run_page: RunPage
) -> None:
    answer = runs_page.add(RunFactory().build(error=MARKUP), owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRun)

    run_page.open_run(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(run_page.errors, Check.ERROR).has_texts([MARKUP])
