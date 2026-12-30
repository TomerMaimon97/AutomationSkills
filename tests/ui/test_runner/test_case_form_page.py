"""UI tests of the form of a test case."""

import pytest

from resources.messages import Check, ServerMessage
from resources.test_data.test_runner.cases_page import (
    PAGE_NAME,
    WRONG_FIELD,
    WRONG_PAGE_NAME,
    CaseFactory,
)
from src.backend.types.record import OwnerToken, StoredList, StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0033")
def test_a_visitor_creates_a_case(runner: TestRunnerManager) -> None:
    """A visitor can create a test case, which stays in their browser and never reaches us.

    Flow: save a new case, reload its page, then look for it through the API.
    """
    title = CaseFactory().title()
    runner.ui.case_form.open()
    runner.ui.case_form.save(title, PAGE_NAME)

    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([title])

    runner.ui.page.reload()
    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([title])

    found = Verify.response(runner.api.cases.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)


@pytest.mark.testcase("TC-0034")
def test_an_edit_can_be_undone(runner: TestRunnerManager, stored_case: StoredRecord) -> None:
    """An edit can be undone from the history, which keeps every version.

    Flow: change the title, restore the first version, check the title and the three versions.
    """
    new_title = CaseFactory().title()
    runner.ui.case.open_record(stored_case.id)
    runner.ui.case.edit.click()
    runner.ui.case_form.save(new_title)
    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([new_title])

    runner.ui.case.restore(stored_case.version)

    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([stored_case.content.title])
    Verify.element(runner.ui.case.versions, Check.HISTORY).has_count(3)


@pytest.mark.testcase("TC-0035")
def test_a_conflicting_edit_is_refused(
    runner: TestRunnerManager, owner: OwnerToken, stored_case: StoredRecord
) -> None:
    """An edit is refused when someone else changed the case first, and overwrites nothing.

    Flow: open the form, change the same case through the API, then save the form.
    """
    runner.ui.case.open_record(stored_case.id)
    runner.ui.case.edit.click()
    Verify.element(runner.ui.case_form.title, Check.TITLE).has_value(stored_case.content.title)
    other = CaseFactory().build()
    changed = runner.api.cases.update(stored_case.id, stored_case.version, other, owner.token)
    Verify.response(changed).has_status(200)

    mine = CaseFactory().title()
    runner.ui.case_form.save(mine)

    Verify.element(runner.ui.case_form.error, Check.ERROR).contains_text(ServerMessage.CONFLICT)
    # What was typed is not lost.
    Verify.element(runner.ui.case_form.title, Check.TITLE).has_value(mine)
    # The change that came first is still stored.
    kept = Verify.response(runner.api.cases.read(stored_case.id)).has_status(200).fits(StoredRecord)
    Verify.value(kept.content.title, Check.TITLE).equals(other.title)


@pytest.mark.testcase("TC-0334")
def test_a_wrong_value_is_refused(runner: TestRunnerManager) -> None:
    """A wrong value is named, what was typed stays in the form, and nothing is stored."""
    title = CaseFactory().title()
    runner.ui.case_form.open()
    runner.ui.case_form.save(title, WRONG_PAGE_NAME)

    Verify.element(runner.ui.case_form.error, Check.ERROR).contains_text(WRONG_FIELD)
    Verify.element(runner.ui.case_form.title, Check.TITLE).has_value(title)
    found = Verify.response(runner.api.cases.find(title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)


@pytest.mark.testcase("TC-0335")
def test_saving_twice_creates_one_case(runner: TestRunnerManager) -> None:
    """A double click on the save button creates only one test case.

    Flow: fill in the form, double-click on save, then search for the case in the list.
    """
    title = CaseFactory().title()
    runner.ui.case_form.open()
    runner.ui.case_form.title.fill(title)
    runner.ui.case_form.page_name.fill(PAGE_NAME)
    runner.ui.case_form.submit.double_click()

    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([title])

    runner.ui.case_list.open()
    runner.ui.case_list.search(title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([title])
