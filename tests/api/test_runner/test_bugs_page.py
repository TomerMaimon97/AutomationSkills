"""API tests of the bugs page of Test Runner."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import BugFactory
from resources.test_data.test_runner.cases_page import FORGED_TOKEN
from src.backend.types.record import StoredList
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0044")
def test_a_made_up_token_cannot_change_bugs(runner: TestRunnerManager) -> None:
    """A made-up token is refused, and no bug is stored."""
    new = BugFactory().build()

    Verify.response(runner.api.bugs.create(new, FORGED_TOKEN)).has_status(401)

    found = Verify.response(runner.api.bugs.find(new.title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)
