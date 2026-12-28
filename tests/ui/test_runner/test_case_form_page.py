"""UI tests of the form of a test case."""

import pytest

from resources.messages import Check, ServerMessage
from resources.test_data.test_runner.cases_page import (
    PAGE_NAME,
    WRONG_FIELD,
    WRONG_PAGE_NAME,
    CaseFactory,
)
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredList, StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0033")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_owner_creates_a_case(runner_site: TestRunnerPages, runner_api: TestRunnerApi) -> None:
    title = CaseFactory().title()
    runner_site.case_form.open()
    runner_site.case_form.save(title, PAGE_NAME)

    Verify.element(runner_site.case.title, Check.TITLE).has_texts([title])
    answer = Verify.response(runner_api.cases.read(runner_site.case.record_id)).has_status(200)
    Verify.value(answer.fits(StoredRecord).content.title, Check.TITLE).equals(title)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0034")
@pytest.mark.requirement("CASES-05", "CASES-06")
@pytest.mark.usefixtures("owner_tab")
def test_an_edit_can_be_undone(runner_site: TestRunnerPages, stored_case: StoredRecord) -> None:
    new_title = CaseFactory().title()
    runner_site.case.open_record(stored_case.id)
    runner_site.case.edit.click()
    runner_site.case_form.save(new_title)
    Verify.element(runner_site.case.title, Check.TITLE).has_texts([new_title])

    runner_site.case.restore(stored_case.version)

    Verify.element(runner_site.case.title, Check.TITLE).has_texts([stored_case.content.title])
    Verify.element(runner_site.case.versions, Check.HISTORY).has_count(3)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0035")
@pytest.mark.requirement("CASES-07")
@pytest.mark.usefixtures("owner_tab")
def test_a_conflicting_edit_is_refused(
    runner_site: TestRunnerPages,
    runner_api: TestRunnerApi,
    owner: OwnerToken,
    stored_case: StoredRecord,
) -> None:
    runner_site.case.open_record(stored_case.id)
    runner_site.case.edit.click()
    Verify.element(runner_site.case_form.title, Check.TITLE).has_value(stored_case.content.title)
    other = CaseFactory().build()
    changed = runner_api.cases.update(stored_case.id, stored_case.version, other, owner.token)
    Verify.response(changed).has_status(200)

    mine = CaseFactory().title()
    runner_site.case_form.save(mine)

    Verify.element(runner_site.case_form.error, Check.ERROR).contains_text(ServerMessage.CONFLICT)
    # What was typed is not lost.
    Verify.element(runner_site.case_form.title, Check.TITLE).has_value(mine)
    kept = Verify.response(runner_api.cases.read(stored_case.id)).has_status(200).fits(StoredRecord)
    Verify.value(kept.content.title, Check.TITLE).equals(other.title)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0334")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_a_wrong_value_is_refused(runner_site: TestRunnerPages, runner_api: TestRunnerApi) -> None:
    title = CaseFactory().title()
    runner_site.case_form.open()
    runner_site.case_form.save(title, WRONG_PAGE_NAME)

    Verify.element(runner_site.case_form.error, Check.ERROR).contains_text(WRONG_FIELD)
    Verify.element(runner_site.case_form.title, Check.TITLE).has_value(title)
    found = Verify.response(runner_api.cases.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0335")
@pytest.mark.requirement("CASES-04")
@pytest.mark.usefixtures("owner_tab")
def test_saving_twice_creates_one_case(
    runner_site: TestRunnerPages, runner_api: TestRunnerApi
) -> None:
    title = CaseFactory().title()
    runner_site.case_form.open()
    runner_site.case_form.title.fill(title)
    runner_site.case_form.page_name.fill(PAGE_NAME)
    runner_site.case_form.submit.double_click()

    Verify.element(runner_site.case.title, Check.TITLE).has_texts([title])
    found = Verify.response(runner_api.cases.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(1)
