"""UI tests of the page of one test case."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import MARKUP, CaseFactory
from src.backend.pages.test_runner.cases_page import CasesPage
from src.backend.types.record import OwnerToken, StoredRecord
from src.pages.test_runner.case_list_page import CaseListPage
from src.pages.test_runner.case_page import CasePage
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0036")
@pytest.mark.requirement("CASES-08")
def test_visitors_see_no_controls_for_changes(
    cases_page: CasesPage,
    owner: OwnerToken,
    stored_case: StoredRecord,
    case_page: CasePage,
    case_list_page: CaseListPage,
) -> None:
    # A second version, because the owner would then see a button to restore the first.
    changed = cases_page.update(stored_case.id, 1, CaseFactory().build(), owner.token)
    title = Verify.response(changed).has_status(200).fits(StoredRecord).content.title

    case_page.open_record(stored_case.id)
    Verify.element(case_page.title, Check.TITLE).has_texts([title])
    Verify.element(case_page.versions, Check.HISTORY).has_count(2)
    for control in (case_page.edit, case_page.archive, case_page.restore_buttons):
        Verify.element(control, Check.CHANGE_BUTTONS).has_count(0)

    case_list_page.open()
    Verify.element(case_list_page.titles.first, Check.LISTED).is_visible()
    Verify.element(case_list_page.create, Check.NEW_LINK).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0038")
@pytest.mark.requirement("CASES-10")
def test_markup_in_a_case_is_shown_as_text(
    cases_page: CasesPage, owner: OwnerToken, case_page: CasePage
) -> None:
    new = CaseFactory().with_markup()
    answer = cases_page.create(new, owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRecord)

    case_page.open_record(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(case_page.title, Check.TITLE).has_texts([new.title])
    Verify.element(case_page.texts, Check.DESCRIPTION).has_texts([MARKUP])
