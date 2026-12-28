"""One-time codes, as an authenticator app makes them."""

import hashlib
import hmac
import time
from base64 import b32decode


class TotpGenerator:
    """Makes TOTP codes from a Base32 secret (RFC 6238, HMAC-SHA1).

    Example:
        TotpGenerator(secret).code()
    """

    step_seconds = 30

    def __init__(self, secret: str, digits: int = 6) -> None:
        self._key = b32decode(secret + "=" * (-len(secret) % 8))
        self._digits = digits

    def code(self, at: float | None = None) -> str:
        """Return the code for a time in seconds since 1970, or for now."""
        counter = int(time.time() if at is None else at) // self.step_seconds
        digest = hmac.digest(self._key, counter.to_bytes(8), hashlib.sha1)
        # The last four bits choose which four bytes become the code (RFC 4226, 5.3).
        offset = digest[-1] & 0xF
        number = int.from_bytes(digest[offset : offset + 4]) & 0x7FFFFFFF
        return str(number % 10**self._digits).zfill(self._digits)
