"""What verifiers of plain data have in common."""

from utilities.integrations.allure_utils.allure_report import AllureReport


class BaseVerifier:
    """Reports a check as a step, and fails when it did not pass."""

    @staticmethod
    def _require(step: str, *, passed: bool, failure: str) -> None:
        """Show the step in the report, and fail with this message unless it passed."""
        with AllureReport.step(step):
            if not passed:
                raise AssertionError(failure)
