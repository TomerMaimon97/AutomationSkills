"""Marks a check that fails because of a known defect of the site under test."""

from types import TracebackType

import pytest

from resources.messages import Failure
from resources.names import Defect


class KnownDefect:
    """Expects the checks inside it to fail because of one known defect.

    The test is then reported as an expected failure with the defect's ID. If the checks
    pass, the test fails, so that a fixed defect is noticed. Other errors are not hidden.

    Wrap only the check of the behaviour that is broken, and do everything else before it.
    When only some environments or cases have the defect, say so with ``exists``: where it is
    false, the checks inside count as usual.

    Example:
        with KnownDefect(Defect.LOGIN_TOTP_COUNT):
            Verify.response(response).has_status(200)
    """

    def __init__(self, defect: Defect, *, exists: bool = True) -> None:
        self._defect = defect
        self._exists = exists

    def __enter__(self) -> None:
        """Start expecting the defect."""

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self._exists:
            return
        if exception is None:
            raise AssertionError(Failure.DEFECT_GONE.format(defect=self._defect))
        if isinstance(exception, AssertionError):
            pytest.xfail(Failure.KNOWN_DEFECT.format(defect=self._defect, failure=exception))
