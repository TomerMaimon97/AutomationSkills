"""Accessibility tests of the dashboard."""

import pytest

from resources.messages import Check
from src.pages.test_runner_pages import TestRunnerPages
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0569")
@pytest.mark.usefixtures("stored_run", "made_up_ai")
def test_dashboard_has_no_severe_accessibility_problems(
    runner_site: TestRunnerPages, axe_scanner: AxeScanner
) -> None:
    runner_site.dashboard.open()
    Verify.element(runner_site.dashboard.runs, Check.LISTED).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner_site.dashboard.go_dark()

    Verify.element(runner_site.dashboard.use_light, Check.DARK_PAGE).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
