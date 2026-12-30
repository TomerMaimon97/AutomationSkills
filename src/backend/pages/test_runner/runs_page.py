"""The test runs page of the Test Runner API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ServerPath
from resources.types.test_runner.runs_page import NewRun
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.json import Json
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class RunsPage:
    """Calls about test runs. Tests decide what to check in the responses."""

    api: ApiClient

    def newest(self) -> Response:
        """List the newest runs."""
        with AllureReport.step(Step.LIST_RUNS):
            return self.api.get(ServerPath.RUNS)

    def add(self, new: NewRun, token: str | None) -> Response:
        """Store a finished run."""
        with AllureReport.step(Step.ADD_RUN):
            return self.api.post(ServerPath.RUNS, new.as_json(), token)

    def add_raw(self, payload: Json, token: str | None) -> Response:
        """Store a run from a raw body, to probe an oversized or malformed upload."""
        with AllureReport.step(Step.ADD_RUN):
            return self.api.post(ServerPath.RUNS, payload, token)
