"""The test cases page of the Test Runner API."""

from collections.abc import Mapping
from dataclasses import dataclass

from resources.messages import Step
from resources.names import Header, ServerPath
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

    def create(
        self, new: NewCase, token: str | None, headers: Mapping[str, str] | None = None
    ) -> Response:
        """Save a new one. Extra headers let a test forge a cookie or an origin."""
        with AllureReport.step(Step.CREATE_RECORD):
            return self.api.post(ServerPath.CASES, new.as_json(), token, headers=headers)

    def create_with_token_in_url(self, new: NewCase, token: str) -> Response:
        """Try to save a new one with the token in the address instead of the header."""
        with AllureReport.step(Step.CREATE_RECORD):
            return self.api.post(f"{ServerPath.CASES}?access_token={token}", new.as_json())

    def probe(
        self, params: Mapping[str, str | int], headers: Mapping[str, str] | None = None
    ) -> Response:
        """Read the cases with raw parameters or headers, for injection, origin and host probes."""
        with AllureReport.step(Step.PROBE_CASES.format(params=params)):
            return self.api.get(ServerPath.CASES, params, headers=headers)

    def override(self, record_id: str, method: str, token: str | None) -> Response:
        """Try to change a case with a POST that hides another method in a header."""
        with AllureReport.step(Step.OVERRIDE_RECORD.format(method=method, record_id=record_id)):
            return self.api.post(
                ServerPath.CASE.format(record_id=record_id),
                token=token,
                headers={Header.METHOD_OVERRIDE: method},
            )

    def delete(self, record_id: str, token: str | None) -> Response:
        """Try to delete a case, which the server does not allow at all."""
        with AllureReport.step(Step.DELETE_RECORD.format(record_id=record_id)):
            return self.api.delete(ServerPath.CASE.format(record_id=record_id), token=token)

    def get_path(self, path: str) -> Response:
        """Request a raw path, to probe for path traversal."""
        with AllureReport.step(Step.PROBE_PATH.format(path=path)):
            return self.api.get(path)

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
