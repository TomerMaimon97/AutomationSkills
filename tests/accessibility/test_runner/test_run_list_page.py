"""Accessibility tests of the run pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner.run_list_page import RunListPage
from src.pages.test_runner.run_page import RunPage
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0449")
@pytest.mark.requirement("RUNS-07")
def test_run_pages_have_no_severe_accessibility_problems(
    run_list_page: RunListPage, run_page: RunPage, stored_run: StoredRun, axe_scanner: AxeScanner
) -> None:
    run_list_page.open()
    Verify.element(run_list_page.run(stored_run.id), Check.LISTED).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    run_page.open_run(stored_run.id)
    Verify.element(run_page.errors, Check.ERROR).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
