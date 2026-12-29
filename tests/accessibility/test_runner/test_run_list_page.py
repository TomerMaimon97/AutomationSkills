"""Accessibility tests of the run pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.test_runner.runs_page import StoredRun
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0449")
def test_run_pages_have_no_severe_accessibility_problems(
    runner: TestRunnerManager, stored_run: StoredRun, axe_scanner: AxeScanner
) -> None:
    """The list of runs and the page of one run have no severe accessibility problems."""
    runner.ui.run_list.open()
    Verify.element(runner.ui.run_list.run(stored_run.id), Check.LISTED).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner.ui.run.open_run(stored_run.id)
    Verify.element(runner.ui.run.errors, Check.ERROR).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
