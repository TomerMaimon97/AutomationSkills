"""UI tests of the page of one bug."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import PAGE_NAME, BugFactory
from resources.types.test_runner.bugs_page import NewBug
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0041")
def test_a_reported_bug_appears_on_its_case(
    runner_site: TestRunnerPages,
    runner_api: TestRunnerApi,
    owner: OwnerToken,
    stored_case: StoredRecord,
) -> None:
    new = NewBug(title=BugFactory().title(), page=PAGE_NAME, test_cases=(stored_case.id,))
    answer = Verify.response(runner_api.bugs.create(new, owner.token)).has_status(201)
    runner_site.bug.open_record(answer.fits(StoredRecord).id)
    Verify.element(runner_site.bug.title, Check.TITLE).has_texts([new.title])

    runner_site.case.open_record(stored_case.id)

    Verify.element(runner_site.case.bugs, Check.LINKED_BUGS).has_texts([new.title])
