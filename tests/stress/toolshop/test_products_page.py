"""Load tests of the Toolshop products page."""

from pathlib import Path

import pytest

from resources.messages import Check
from resources.names import Scenario
from utilities.integrations.locust_utils.locust_runner import LoadRunner
from utilities.verifications.verify import Verify


@pytest.mark.load
@pytest.mark.testcase("TC-0030")
def test_search_answers_every_request_of_all_visitors(load_runner: LoadRunner) -> None:
    """The search answers every request while many visitors use it at the same time."""
    result = load_runner.run(Path(Scenario.TOOLSHOP_PRODUCTS))

    Verify.value(result.requests, Check.REQUESTS).differs_from(0)
    Verify.value(result.failures, Check.FAILED_REQUESTS).equals(0)
