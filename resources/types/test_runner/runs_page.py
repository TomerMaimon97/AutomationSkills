"""Test runs that tests make."""

from dataclasses import dataclass
from datetime import datetime

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class NewRun:
    """A run that is not stored yet, with a passed test, a known bug and a failure."""

    started_at: datetime
    case_id: str
    error: str

    def as_json(self) -> Json:
        """Return the fields as the API expects them, with the failure last."""
        test = "tests/ui/saucedemo/test_login_page.py::test_{name}"
        return {
            "site": "saucedemo",
            "environment": "staging",
            "started_at": self.started_at.isoformat(),
            "finished_at": self.started_at.isoformat(),
            "results": [
                {"test": test.format(name="that_passes"), "status": "passed", "duration_ms": 5},
                {
                    "test": test.format(name="with_a_known_bug"),
                    "status": "known_defect",
                    "duration_ms": 5,
                    "bug_id": "HOME-DEFECT-01",
                },
                {
                    "test": test.format(name="that_fails"),
                    "status": "failed",
                    "duration_ms": 5,
                    "case_id": self.case_id,
                    "message": self.error,
                    "steps": [{"name": "Open the page", "status": "failed"}],
                },
            ],
        }
