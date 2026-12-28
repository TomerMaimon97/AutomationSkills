"""JWT integration: checks the tokens of signed-in users."""

from collections.abc import Callable
from typing import Final, Self

import jwt

# Public-key algorithms only. A shared-secret one would let a public key sign tokens.
ALGORITHMS: Final = ("ES256", "RS256")
_KEYS_PATH: Final = "/.well-known/jwks.json"
_REQUIRED: Final = ["exp", "iat", "iss", "aud", "sub"]


class InvalidTokenError(Exception):
    """The token does not prove who sent it."""


class JwtVerifier:
    """Checks who a token was issued to.

    Example:
        user_id = JwtVerifier.from_issuer(issuer, audience).user_id(token)
    """

    clock_seconds = 5
    answer_seconds = 5

    def __init__(self, issuer: str, audience: str, find_key: Callable[[str], jwt.PyJWK]) -> None:
        self._issuer = issuer
        self._audience = audience
        self.find_key = find_key

    @classmethod
    def from_issuer(cls, issuer: str, audience: str) -> Self:
        """Use the public keys that the issuer publishes.

        They are kept for a few minutes, and an unknown key fetches them again at
        most twice a minute, so that made-up tokens cannot flood the issuer.
        """
        keys = jwt.PyJWKClient(issuer + _KEYS_PATH, timeout=cls.answer_seconds)
        return cls(issuer, audience, keys.get_signing_key)

    def user_id(self, token: str) -> str:
        """Return the ID of the user that the token was issued to.

        Raises:
            InvalidTokenError: If the token is forged, expired or meant for something else.
        """
        try:
            key = self.find_key(jwt.get_unverified_header(token).get("kid", ""))
            if key.algorithm_name not in ALGORITHMS:
                raise InvalidTokenError
            claims = jwt.decode(
                token,
                key,
                algorithms=[key.algorithm_name],
                audience=self._audience,
                issuer=self._issuer,
                leeway=self.clock_seconds,
                options={"require": _REQUIRED},
            )
        except jwt.PyJWTError:
            # The original error may quote the token.
            raise InvalidTokenError from None
        return str(claims["sub"])
