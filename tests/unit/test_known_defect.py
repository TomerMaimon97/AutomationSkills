"""Tests for the marking of known defects."""

import pytest

from resources.names import Defect
from resources.test_data.products import OTHER_ERROR
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify

DEFECT = Defect.LOGIN_TOTP_COUNT


def test_a_failing_check_is_reported_as_the_known_defect() -> None:
    """A check that fails because of a known defect is reported with the ID of the defect."""
    with pytest.raises(pytest.xfail.Exception) as caught, KnownDefect(DEFECT):
        Verify.value(1).equals(2)

    Verify.items(str(caught.value)).includes(DEFECT)


def test_a_passing_check_fails_the_test_because_the_defect_is_gone() -> None:
    """A check that passes fails the test, so that we notice that the defect is gone."""
    with pytest.raises(AssertionError, match=DEFECT), KnownDefect(DEFECT):
        Verify.value(1).equals(1)


def test_another_error_is_not_hidden() -> None:
    """An error that is not a failed check is reported as usual."""
    with pytest.raises(ValueError, match=OTHER_ERROR), KnownDefect(DEFECT):
        raise ValueError(OTHER_ERROR)


def test_checks_count_as_usual_where_the_defect_does_not_exist() -> None:
    """Where the defect does not exist, a check passes and fails as any other."""
    with KnownDefect(DEFECT, exists=False):
        Verify.value(1).equals(1)

    with pytest.raises(AssertionError), KnownDefect(DEFECT, exists=False):
        Verify.value(1).equals(2)
