"""Accessibility tests of the bug pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.record import StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0045")
@pytest.mark.requirement("BUGS-07")
@pytest.mark.usefixtures("owner_tab")
def test_bugs_pages_have_no_severe_accessibility_problems(
    runner_site: TestRunnerPages, stored_bug: StoredRecord, axe_scanner: AxeScanner
) -> None:
    runner_site.bug_list.open()
    Verify.element(runner_site.bug_list.titles.first, Check.LISTED).is_visible()
    Verify.element(runner_site.bug_list.create, Check.NEW_LINK).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner_site.bug.open_record(stored_bug.id)
    Verify.element(runner_site.bug.edit, Check.CHANGE_BUTTONS).is_visible()
    Verify.element(runner_site.bug.versions, Check.HISTORY).has_count(1)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner_site.bug.edit.click()
    Verify.element(runner_site.bug_form.title, Check.TITLE).has_value(stored_bug.content.title)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
