"""UI tests of the page of one bug."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import PAGE_NAME, BugFactory
from resources.types.test_runner.bugs_page import NewBug
from src.backend.types.record import OwnerToken, StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0041")
def test_a_reported_bug_appears_on_its_case(
    runner: TestRunnerManager, owner: OwnerToken, stored_case: StoredRecord
) -> None:
    """A bug that names a test case is shown on the page of that case.

    Flow: report the bug through the API, open its own page, then open the page of the case.
    """
    new = NewBug(title=BugFactory().title(), page=PAGE_NAME, test_cases=(stored_case.id,))
    answer = Verify.response(runner.api.bugs.create(new, owner.token)).has_status(201)
    runner.ui.bug.open_record(answer.fits(StoredRecord).id)
    Verify.element(runner.ui.bug.title, Check.TITLE).has_texts([new.title])

    runner.ui.case.open_record(stored_case.id)

    Verify.element(runner.ui.case.bugs, Check.LINKED_BUGS).has_texts([new.title])
