"""Tests for the JWT token forger used by the penetration tests."""

from resources.messages import Check
from resources.test_data.tokens import (
    ADMIN_CLAIM,
    OTHER_SUBJECT,
    OWN_CLAIMS,
    REAL_KEY,
    WEAK_KEY,
    WRONG_KEY,
)
from utilities.security.token_forger import TokenForger
from utilities.verifications.verify import Verify


def test_none_algorithm_token_carries_no_signature() -> None:
    """A 'none' token has the given claims and an empty signature part."""
    token = TokenForger().none_algorithm(OWN_CLAIMS)

    signature = token.split(".")[2]
    Verify.value(signature, Check.VALUE).equals("")
    Verify.value(TokenForger().claims_of(token), Check.VALUE).equals(OWN_CLAIMS)


def test_changed_claims_keep_the_original_signature() -> None:
    """Tampering changes the claims but leaves the real signature, which no longer matches."""
    forger = TokenForger()
    real = forger.signed_with(OWN_CLAIMS, REAL_KEY)

    tampered = forger.with_changed_claims(real, OTHER_SUBJECT)

    Verify.value(tampered.split(".")[2], Check.VALUE).equals(real.split(".")[2])
    Verify.value(forger.claims_of(tampered)["sub"], Check.VALUE).equals(OTHER_SUBJECT["sub"])
    # A server that checks the signature must reject this, because the claims no longer match it.
    Verify.value(forger.is_signed_with(tampered, REAL_KEY), Check.VALUE).equals(expected=False)


def test_a_token_is_recognised_only_by_its_own_key() -> None:
    """A re-signed token matches the key that signed it, and no other."""
    forger = TokenForger()
    token = forger.signed_with({**OWN_CLAIMS, **ADMIN_CLAIM}, WEAK_KEY)

    Verify.value(forger.is_signed_with(token, WEAK_KEY), Check.VALUE).equals(expected=True)
    Verify.value(forger.is_signed_with(token, WRONG_KEY), Check.VALUE).equals(expected=False)


def test_claims_survive_a_round_trip() -> None:
    """The claims put into a token come back unchanged."""
    token = TokenForger().signed_with(OWN_CLAIMS, REAL_KEY)

    Verify.value(TokenForger().claims_of(token), Check.VALUE).equals(OWN_CLAIMS)
