"""Accessibility tests of the case pages, which start from the list."""

import pytest

from resources.messages import Check
from src.backend.types.record import StoredRecord
from src.frontend.pages.test_runner.case_form_page import CaseFormPage
from src.frontend.pages.test_runner.case_list_page import CaseListPage
from src.frontend.pages.test_runner.case_page import CasePage
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0040")
@pytest.mark.requirement("CASES-14")
@pytest.mark.usefixtures("owner_tab")
def test_cases_pages_have_no_severe_accessibility_problems(
    case_list_page: CaseListPage,
    case_page: CasePage,
    case_form_page: CaseFormPage,
    stored_case: StoredRecord,
    axe_scanner: AxeScanner,
) -> None:
    case_list_page.open()
    Verify.element(case_list_page.titles.first, Check.LISTED).is_visible()
    Verify.element(case_list_page.create, Check.NEW_LINK).is_visible()
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    case_page.open_record(stored_case.id)
    Verify.element(case_page.edit, Check.CHANGE_BUTTONS).is_visible()
    Verify.element(case_page.versions, Check.HISTORY).has_count(1)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    case_page.edit.click()
    Verify.element(case_form_page.title, Check.TITLE).has_value(stored_case.content.title)
    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])
