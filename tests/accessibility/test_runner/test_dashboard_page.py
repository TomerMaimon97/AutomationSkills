"""Accessibility tests of the dashboard."""

import pytest

from resources.messages import Check
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0569")
@pytest.mark.usefixtures("stored_run", "made_up_ai")
def test_dashboard_has_no_severe_accessibility_problems(
    runner: TestRunnerManager, axe_scanner: AxeScanner
) -> None:
    """The dashboard has no severe accessibility problems, in light and in dark colours."""
    runner.ui.dashboard.open()
    Verify.element(runner.ui.dashboard.runs, Check.LISTED).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner.ui.dashboard.go_dark()

    Verify.element(runner.ui.dashboard.use_light, Check.DARK_PAGE).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
