"""Data for testing the token forger. The keys here are samples, not real secrets."""

from utilities.types.json import Json

# A sample signing key, and a weak one an attacker would guess, for the unit tests only.
REAL_KEY = "a-strong-signing-key-for-tests"
WEAK_KEY = "secret"
WRONG_KEY = "not-the-key"
OWN_CLAIMS: dict[str, Json] = {"sub": 1, "role": "user"}
OTHER_SUBJECT: dict[str, Json] = {"sub": 2}
ADMIN_CLAIM: dict[str, Json] = {"role": "admin"}
