"""Tests that secrets stay out of reports and logs."""

import pytest

from resources.test_data.reports import SECRETS_HIDDEN, TEXTS_WITH_SECRETS, WITH_SECRETS
from utilities.security.secret_hider import SecretHider
from utilities.verifications.verify import Verify


def test_hides_secrets_at_any_depth() -> None:
    """Secrets are hidden however deep they are in the data."""
    Verify.value(SecretHider.hide(WITH_SECRETS)).equals(SECRETS_HIDDEN)


@pytest.mark.parametrize(("text", "hidden"), TEXTS_WITH_SECRETS)
def test_hides_secrets_in_text(text: str, hidden: str) -> None:
    """Secrets are hidden in plain text too."""
    Verify.value(SecretHider.hide_in_text(text)).equals(hidden)
