"""API tests of the test runs page of Test Runner."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import FORGED_TOKEN
from resources.test_data.test_runner.runs_page import RunFactory
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken
from src.backend.types.test_runner.runs_page import StoredRun, StoredRuns
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0438")
@pytest.mark.requirement("RUNS-04")
def test_only_the_owner_can_add_a_run(runner_api: TestRunnerApi) -> None:
    new = RunFactory().build()

    Verify.response(runner_api.runs.add(new, None)).has_status(401)
    Verify.response(runner_api.runs.add(new, FORGED_TOKEN)).has_status(401)

    found = Verify.response(runner_api.runs.newest()).has_status(200).fits(StoredRuns)
    Verify.items([run.started_at for run in found.items]).excludes(new.started_at)


@pytest.mark.private_only
@pytest.mark.requires_feature("runs")
@pytest.mark.testcase("TC-0443")
@pytest.mark.requirement("RUNS-05")
def test_the_same_run_is_refused_the_second_time(
    runner_api: TestRunnerApi, owner: OwnerToken
) -> None:
    new = RunFactory().build()
    stored = Verify.response(runner_api.runs.add(new, owner.token)).has_status(201).fits(StoredRun)

    Verify.response(runner_api.runs.add(new, owner.token)).has_status(409)

    found = Verify.response(runner_api.runs.newest()).has_status(200).fits(StoredRuns)
    same = [run.id for run in found.items if run.started_at == new.started_at]
    Verify.value(same, Check.LISTED).equals([stored.id])
