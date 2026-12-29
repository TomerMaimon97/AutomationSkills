"""Accessibility tests of the bug pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.record import StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0045")
def test_bugs_pages_have_no_severe_accessibility_problems(
    runner: TestRunnerManager, stored_bug: StoredRecord, axe_scanner: AxeScanner
) -> None:
    """The list, the page and the form of bugs have no severe accessibility problems.

    Flow: open each page, wait until its content is there, then scan it.
    """
    runner.ui.bug_list.open()
    Verify.element(runner.ui.bug_list.titles.first, Check.LISTED).is_visible()
    Verify.element(runner.ui.bug_list.create, Check.NEW_LINK).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner.ui.bug.open_record(stored_bug.id)
    Verify.element(runner.ui.bug.edit, Check.CHANGE_BUTTONS).is_visible()
    Verify.element(runner.ui.bug.versions, Check.HISTORY).has_count(1)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner.ui.bug.edit.click()
    Verify.element(runner.ui.bug_form.title, Check.TITLE).has_value(stored_bug.content.title)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
