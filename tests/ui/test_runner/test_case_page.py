"""UI tests of the page of one test case."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import MARKUP, CaseFactory
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0036")
@pytest.mark.requirement("CASES-08")
def test_visitors_see_no_controls_for_changes(
    runner_api: TestRunnerApi,
    owner: OwnerToken,
    stored_case: StoredRecord,
    runner_site: TestRunnerPages,
) -> None:
    # A second version, because the owner would then see a button to restore the first.
    changed = runner_api.cases.update(stored_case.id, 1, CaseFactory().build(), owner.token)
    title = Verify.response(changed).has_status(200).fits(StoredRecord).content.title

    runner_site.case.open_record(stored_case.id)
    Verify.element(runner_site.case.title, Check.TITLE).has_texts([title])
    Verify.element(runner_site.case.versions, Check.HISTORY).has_count(2)
    for control in (
        runner_site.case.edit,
        runner_site.case.archive,
        runner_site.case.restore_buttons,
    ):
        Verify.element(control, Check.CHANGE_BUTTONS).has_count(0)

    runner_site.case_list.open()
    Verify.element(runner_site.case_list.titles.first, Check.LISTED).is_visible()
    Verify.element(runner_site.case_list.create, Check.NEW_LINK).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0038")
@pytest.mark.requirement("CASES-10")
def test_markup_in_a_case_is_shown_as_text(
    runner_api: TestRunnerApi, owner: OwnerToken, runner_site: TestRunnerPages
) -> None:
    new = CaseFactory().with_markup()
    answer = runner_api.cases.create(new, owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRecord)

    runner_site.case.open_record(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner_site.case.title, Check.TITLE).has_texts([new.title])
    Verify.element(runner_site.case.texts, Check.DESCRIPTION).has_texts([MARKUP])
