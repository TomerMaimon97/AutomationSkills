"""Test data for test runs."""

import secrets
from datetime import UTC, datetime, timedelta

from resources.types.test_runner.runs_page import NewRun
from utilities.types.json import Json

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
        # The clock of Windows ticks slowly, so tests side by side could share a time.
        apart = timedelta(microseconds=secrets.randbelow(1_000_000))
        return NewRun(started_at=datetime.now(UTC) - apart, case_id=case_id, error=error)


# --- Penetration-test data -------------------------------------------------

# A run upload over the server's size cap, which it must refuse before reading it all. TC-0593.
OVERSIZED_RUN: Json = {"filler": "x" * 1_100_000}
