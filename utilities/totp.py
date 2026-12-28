"""One-time codes, as an authenticator app makes them."""

import binascii
import hashlib
import hmac
import time
from base64 import b32decode
from itertools import count
from typing import NoReturn

from resources.messages import Failure


class TotpGenerator:
    """Makes TOTP codes from a Base32 secret (RFC 6238, HMAC-SHA1).

    Example:
        TotpGenerator(secret).code()
    """

    step_seconds = 30
    # Servers often accept the codes just before and after the current one.
    near_steps = 3

    def __init__(self, secret: str, digits: int = 6) -> None:
        self._digits = digits
        try:
            self._key = b32decode(secret + "=" * (-len(secret) % 8))
        except binascii.Error:
            pass
        else:
            return
        self._refuse()

    def code(self, at: float | None = None) -> str:
        """Return the code for a time in seconds since 1970, or for now."""
        counter = int(time.time() if at is None else at) // self.step_seconds
        return self._code_of_step(counter)

    def wrong_code(self, at: float | None = None) -> str:
        """Return a code that is not valid at a time, or now, nor shortly before or after it."""
        counter = int(time.time() if at is None else at) // self.step_seconds
        near = range(max(counter - self.near_steps, 0), counter + self.near_steps + 1)
        valid = {self._code_of_step(step) for step in near}
        candidates = (str(number).zfill(self._digits) for number in count())
        return next(code for code in candidates if code not in valid)

    @staticmethod
    def _refuse() -> NoReturn:
        """Raise apart from the secret: pytest prints the arguments of the failing function."""
        raise ValueError(Failure.BAD_BASE32)

    def _code_of_step(self, counter: int) -> str:
        digest = hmac.digest(self._key, counter.to_bytes(8), hashlib.sha1)
        # The last four bits choose which four bytes become the code (RFC 4226, 5.3).
        offset = digest[-1] & 0xF
        number = int.from_bytes(digest[offset : offset + 4]) & 0x7FFFFFFF
        return str(number % 10**self._digits).zfill(self._digits)
