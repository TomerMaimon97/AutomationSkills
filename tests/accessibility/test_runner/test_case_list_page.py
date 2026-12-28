"""Accessibility tests of the case pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.record import StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0040")
@pytest.mark.requirement("CASES-14")
@pytest.mark.usefixtures("owner_tab")
def test_cases_pages_have_no_severe_accessibility_problems(
    runner_site: TestRunnerPages, stored_case: StoredRecord, axe_scanner: AxeScanner
) -> None:
    runner_site.case_list.open()
    Verify.element(runner_site.case_list.titles.first, Check.LISTED).is_visible()
    Verify.element(runner_site.case_list.create, Check.NEW_LINK).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner_site.case.open_record(stored_case.id)
    Verify.element(runner_site.case.edit, Check.CHANGE_BUTTONS).is_visible()
    Verify.element(runner_site.case.versions, Check.HISTORY).has_count(1)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner_site.case.edit.click()
    Verify.element(runner_site.case_form.title, Check.TITLE).has_value(stored_case.content.title)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
