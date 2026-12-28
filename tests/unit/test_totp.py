"""Tests for the TOTP code generator."""

import pytest

from resources.test_data.totp import RFC_CODES, RFC_DIGITS, RFC_KEY
from utilities.totp import TotpGenerator
from utilities.verifications import ValueVerifier


@pytest.mark.parametrize(("at", "code"), RFC_CODES)
def test_codes_match_the_rfc_examples(at: int, code: str) -> None:
    ValueVerifier(TotpGenerator(RFC_KEY, digits=RFC_DIGITS).code(at)).equals(code)


@pytest.mark.parametrize(("at", "code"), RFC_CODES)
def test_codes_have_six_digits_by_default(at: int, code: str) -> None:
    ValueVerifier(TotpGenerator(RFC_KEY).code(at)).equals(code[-6:])
