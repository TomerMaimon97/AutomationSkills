"""UI tests of the form of a test case."""

import pytest

from resources.messages import Check, ServerMessage
from resources.test_data.test_runner.cases_page import (
    PAGE_NAME,
    WRONG_FIELD,
    WRONG_PAGE_NAME,
    CaseFactory,
)
from src.backend.pages.test_runner.cases_page import CasesPage
from src.backend.types.record import OwnerToken, StoredList, StoredRecord
from src.pages.test_runner.case_form_page import CaseFormPage
from src.pages.test_runner.case_page import CasePage
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0033")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_owner_creates_a_case(
    case_form_page: CaseFormPage, case_page: CasePage, cases_page: CasesPage
) -> None:
    title = CaseFactory().title()
    case_form_page.open()
    case_form_page.save(title, PAGE_NAME)

    Verify.element(case_page.title, Check.TITLE).has_texts([title])
    answer = Verify.response(cases_page.read(case_page.record_id)).has_status(200)
    Verify.value(answer.fits(StoredRecord).content.title, Check.TITLE).equals(title)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0034")
@pytest.mark.requirement("CASES-05", "CASES-06")
@pytest.mark.usefixtures("owner_tab")
def test_an_edit_can_be_undone(
    case_form_page: CaseFormPage, case_page: CasePage, stored_case: StoredRecord
) -> None:
    new_title = CaseFactory().title()
    case_page.open_record(stored_case.id)
    case_page.edit.click()
    case_form_page.save(new_title)
    Verify.element(case_page.title, Check.TITLE).has_texts([new_title])

    case_page.restore(stored_case.version)

    Verify.element(case_page.title, Check.TITLE).has_texts([stored_case.content.title])
    Verify.element(case_page.versions, Check.HISTORY).has_count(3)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0035")
@pytest.mark.requirement("CASES-07")
@pytest.mark.usefixtures("owner_tab")
def test_a_conflicting_edit_is_refused(
    case_form_page: CaseFormPage,
    case_page: CasePage,
    cases_page: CasesPage,
    owner: OwnerToken,
    stored_case: StoredRecord,
) -> None:
    case_page.open_record(stored_case.id)
    case_page.edit.click()
    Verify.element(case_form_page.title, Check.TITLE).has_value(stored_case.content.title)
    other = CaseFactory().build()
    changed = cases_page.update(stored_case.id, stored_case.version, other, owner.token)
    Verify.response(changed).has_status(200)

    mine = CaseFactory().title()
    case_form_page.save(mine)

    Verify.element(case_form_page.error, Check.ERROR).contains_text(ServerMessage.CONFLICT)
    # What was typed is not lost.
    Verify.element(case_form_page.title, Check.TITLE).has_value(mine)
    kept = Verify.response(cases_page.read(stored_case.id)).has_status(200).fits(StoredRecord)
    Verify.value(kept.content.title, Check.TITLE).equals(other.title)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0334")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_a_wrong_value_is_refused(case_form_page: CaseFormPage, cases_page: CasesPage) -> None:
    title = CaseFactory().title()
    case_form_page.open()
    case_form_page.save(title, WRONG_PAGE_NAME)

    Verify.element(case_form_page.error, Check.ERROR).contains_text(WRONG_FIELD)
    Verify.element(case_form_page.title, Check.TITLE).has_value(title)
    found = Verify.response(cases_page.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0335")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_saving_twice_creates_one_case(
    case_form_page: CaseFormPage, case_page: CasePage, cases_page: CasesPage
) -> None:
    title = CaseFactory().title()
    case_form_page.open()
    case_form_page.title.fill(title)
    case_form_page.page_name.fill(PAGE_NAME)
    case_form_page.submit.double_click()

    Verify.element(case_page.title, Check.TITLE).has_texts([title])
    found = Verify.response(cases_page.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(1)
