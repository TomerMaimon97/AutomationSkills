"""Test data for test runs."""

from datetime import UTC, datetime

from resources.types.test_runner.runs_page import NewRun

FAILED_TITLE = "That fails"
TITLES = [FAILED_TITLE, "With a known bug", "That passes"]
KNOWN_BUG = "HOME-DEFECT-01"
OWN_ENVIRONMENT = "Staging"
OTHER_ENVIRONMENT = "Prod"
ERROR = "expected 200, got 500"


class RunFactory:
    """Makes runs that start at different times. Nothing is stored."""

    def build(self, case_id: str = "TC-0001", error: str = ERROR) -> NewRun:
        """Return a new run whose failed test belongs to this test case."""
        return NewRun(started_at=datetime.now(UTC), case_id=case_id, error=error)
