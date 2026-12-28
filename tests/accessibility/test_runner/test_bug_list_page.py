"""Accessibility tests of the bug pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.record import StoredRecord
from src.frontend.pages.test_runner.bug_form_page import BugFormPage
from src.frontend.pages.test_runner.bug_list_page import BugListPage
from src.frontend.pages.test_runner.bug_page import BugPage
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0045")
@pytest.mark.requirement("BUGS-07")
@pytest.mark.usefixtures("owner_tab")
def test_bugs_pages_have_no_severe_accessibility_problems(
    bug_list_page: BugListPage,
    bug_page: BugPage,
    bug_form_page: BugFormPage,
    stored_bug: StoredRecord,
    axe_scanner: AxeScanner,
) -> None:
    bug_list_page.open()
    Verify.element(bug_list_page.titles.first, Check.LISTED).is_visible()
    Verify.element(bug_list_page.create, Check.NEW_LINK).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    bug_page.open_record(stored_bug.id)
    Verify.element(bug_page.edit, Check.CHANGE_BUTTONS).is_visible()
    Verify.element(bug_page.versions, Check.HISTORY).has_count(1)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    bug_page.edit.click()
    Verify.element(bug_form_page.title, Check.TITLE).has_value(stored_bug.content.title)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
