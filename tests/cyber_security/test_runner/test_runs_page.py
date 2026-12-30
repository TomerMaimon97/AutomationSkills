"""A penetration test against the Test Runner runs API: uploads must be size-capped."""

import pytest

from resources.test_data.test_runner.runs_page import OVERSIZED_RUN
from src.backend.types.record import OwnerToken
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0593")
def test_an_oversized_run_upload_is_refused(runner: TestRunnerManager, owner: OwnerToken) -> None:
    """A run upload over the server's size cap is refused before it is read in full."""
    response = runner.api.runs.add_raw(OVERSIZED_RUN, owner.token)

    Verify.response(response).has_status(413)
