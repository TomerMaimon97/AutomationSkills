"""Tests for the marking of known defects."""

import pytest

from resources.names import Defect
from resources.test_data.products import OTHER_ERROR
from utilities.known_defect import KnownDefect
from utilities.verifications import ItemsVerifier, ValueVerifier

DEFECT = Defect.LOGIN_TOTP_COUNT


def test_a_failing_check_is_reported_as_the_known_defect() -> None:
    with pytest.raises(pytest.xfail.Exception) as caught, KnownDefect(DEFECT):
        ValueVerifier(1).equals(2)

    ItemsVerifier(str(caught.value)).includes(DEFECT)


def test_a_passing_check_fails_the_test_because_the_defect_is_gone() -> None:
    with pytest.raises(AssertionError, match=DEFECT), KnownDefect(DEFECT):
        ValueVerifier(1).equals(1)


def test_another_error_is_not_hidden() -> None:
    with pytest.raises(ValueError, match=OTHER_ERROR), KnownDefect(DEFECT):
        raise ValueError(OTHER_ERROR)
