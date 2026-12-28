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
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0413")
@pytest.mark.requirement("RUNS-01", "RUNS-02")
def test_a_run_shows_its_failures_first(
    runner_site: TestRunnerPages, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    runner_site.run.open_run(stored_run.id)

    Verify.element(runner_site.run.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(runner_site.run.errors, Check.ERROR).has_texts([ERROR])
    Verify.element(runner_site.run.cases, Check.LINKED_CASES).has_texts([stored_case.id])
    Verify.element(runner_site.run.bugs, Check.LINKED_BUGS).has_texts([KNOWN_BUG])


@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0425")
@pytest.mark.requirement("RUNS-03")
def test_a_case_shows_its_latest_results(
    runner_site: TestRunnerPages, stored_run: StoredRun, stored_case: StoredRecord
) -> None:
    runner_site.case.open_record(stored_case.id)
    Verify.element(runner_site.case.runs, Check.LISTED).has_count(1)

    runner_site.case.runs.click()

    Verify.element(runner_site.run.tests.first, Check.LISTED).contains_text(FAILED_TITLE)
    Verify.value(runner_site.page.path, Check.ADDRESS).equals(
        f"{runner_site.run.path}/{stored_run.id}"
    )


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0432")
@pytest.mark.requirement("RUNS-06")
def test_markup_in_an_error_is_shown_as_text(
    runner_api: TestRunnerApi, owner: OwnerToken, runner_site: TestRunnerPages
) -> None:
    answer = runner_api.runs.add(RunFactory().build(error=MARKUP), owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRun)

    runner_site.run.open_run(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner_site.run.errors, Check.ERROR).has_texts([MARKUP])
