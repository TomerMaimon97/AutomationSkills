"""Tests for the TOTP code generator."""

import pytest

from resources.messages import Failure
from resources.test_data.totp import BROKEN_KEY, RFC_CODES, RFC_DIGITS, RFC_KEY
from utilities.security.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.mark.parametrize(("at", "code"), RFC_CODES)
def test_codes_match_the_rfc_examples(at: int, code: str) -> None:
    """The codes equal the examples of the official standard."""
    Verify.value(TotpGenerator(RFC_KEY, digits=RFC_DIGITS).code(at)).equals(code)


@pytest.mark.parametrize(("at", "code"), RFC_CODES)
def test_codes_have_six_digits_by_default(at: int, code: str) -> None:
    """Without other settings, a code has six digits."""
    Verify.value(TotpGenerator(RFC_KEY).code(at)).equals(code[-6:])


@pytest.mark.parametrize("step", range(100))
def test_wrong_code_is_not_valid_shortly_before_or_after(step: int) -> None:
    """A code that is meant to be wrong is also not valid just before or after this moment."""
    # With one digit, the first candidate is often a valid code.
    generator = TotpGenerator(RFC_KEY, digits=1)
    now = step * generator.step_seconds

    near = [generator.code(max(now + shift * generator.step_seconds, 0)) for shift in range(-2, 3)]
    Verify.items(near).excludes(generator.wrong_code(now))


def test_a_broken_secret_is_not_shown() -> None:
    """A secret that cannot be read is not shown in the error."""
    with pytest.raises(ValueError, match=Failure.BAD_BASE32) as caught:
        TotpGenerator(BROKEN_KEY)

    Verify.value(caught.value.__context__).equals(None)
    # Pytest prints the arguments of the function that failed.
    Verify.items(str(caught.traceback[-1].frame.f_locals)).excludes(BROKEN_KEY)
