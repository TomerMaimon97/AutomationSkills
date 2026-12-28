"""API tests of the test cases page of Test Runner."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import FORGED_TOKEN, CaseFactory
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import StoredList
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0037")
@pytest.mark.requirement("CASES-09")
def test_only_the_owner_can_change_cases(runner_api: TestRunnerApi) -> None:
    new = CaseFactory().build()

    Verify.response(runner_api.cases.create(new, None)).has_status(401)
    Verify.response(runner_api.cases.create(new, FORGED_TOKEN)).has_status(401)

    found = Verify.response(runner_api.cases.find(new.title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)
