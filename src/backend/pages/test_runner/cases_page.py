"""The test cases page of the Test Runner API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ServerPath
from resources.types.test_runner.cases_page import NewCase
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class CasesPage:
    """Calls about test cases. Tests decide what to check in the responses."""

    api: ApiClient

    def find(self, text: str) -> Response:
        """Search by ID or title."""
        with AllureReport.step(Step.FIND_RECORD.format(text=text)):
            return self.api.get(ServerPath.CASES, {"search": text})

    def create(self, new: NewCase, token: str | None) -> Response:
        """Save a new one."""
        with AllureReport.step(Step.CREATE_RECORD):
            return self.api.post(ServerPath.CASES, new.as_json(), token)

    def read(self, record_id: str) -> Response:
        """Read one."""
        with AllureReport.step(Step.READ_RECORD.format(record_id=record_id)):
            return self.api.get(ServerPath.CASE.format(record_id=record_id))

    def update(self, record_id: str, version: int, new: NewCase, token: str) -> Response:
        """Replace the content of one."""
        with AllureReport.step(Step.CHANGE_RECORD.format(record_id=record_id)):
            return self.api.put(
                ServerPath.CASE.format(record_id=record_id),
                {"version": version, "content": new.as_json()},
                token,
            )
