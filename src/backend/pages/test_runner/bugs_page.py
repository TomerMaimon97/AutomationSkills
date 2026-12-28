"""The bugs page of the Test Runner API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ServerPath
from resources.types.test_runner.bugs_page import NewBug
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class BugsPage:
    """Calls about bugs. Tests decide what to check in the responses."""

    api: ApiClient

    def find(self, text: str) -> Response:
        """Search by ID or title."""
        with AllureReport.step(Step.FIND_RECORD.format(text=text)):
            return self.api.get(ServerPath.BUGS, {"search": text})

    def create(self, new: NewBug, token: str | None) -> Response:
        """Save a new one."""
        with AllureReport.step(Step.CREATE_RECORD):
            return self.api.post(ServerPath.BUGS, new.as_json(), token)

    def update(self, record_id: str, version: int, new: NewBug, token: str | None) -> Response:
        """Change one that had this version when it was read."""
        with AllureReport.step(Step.CHANGE_RECORD.format(record_id=record_id)):
            path = ServerPath.BUG.format(record_id=record_id)
            return self.api.put(path, {"version": version, "content": new.as_json()}, token)
