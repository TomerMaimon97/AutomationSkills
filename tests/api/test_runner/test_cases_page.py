"""API tests of the test cases page of Test Runner."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import FORGED_TOKEN, CaseFactory
from src.backend.types.record import StoredList
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0037")
def test_a_made_up_token_cannot_change_cases(runner: TestRunnerManager) -> None:
    """A made-up token is refused, and no test case is stored."""
    new = CaseFactory().build()

    Verify.response(runner.api.cases.create(new, FORGED_TOKEN)).has_status(401)

    found = Verify.response(runner.api.cases.find(new.title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)
