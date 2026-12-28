"""API tests of the bugs page of Test Runner."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import BugFactory
from resources.test_data.test_runner.cases_page import FORGED_TOKEN
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import StoredList
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0044")
@pytest.mark.requirement("BUGS-06")
def test_only_the_owner_can_change_bugs(runner_api: TestRunnerApi) -> None:
    new = BugFactory().build()

    Verify.response(runner_api.bugs.create(new, None)).has_status(401)
    Verify.response(runner_api.bugs.create(new, FORGED_TOKEN)).has_status(401)

    found = Verify.response(runner_api.bugs.find(new.title)).has_status(200).fits(StoredList)
    Verify.value(found.total, Check.TOTAL).equals(0)
