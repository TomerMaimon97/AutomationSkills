"""Forges JSON Web Tokens for penetration tests, using the standard library only."""

import hashlib
import hmac
import json
from base64 import urlsafe_b64decode, urlsafe_b64encode

from utilities.types.json import Json


class TokenForger:
    """Builds tampered or re-signed JWTs, to prove that a server verifies them.

    The tokens it makes are secrets: keep them out of step names and reports, and send them
    only through ``ApiClient``, which hides them from its errors.
    """

    def none_algorithm(self, claims: dict[str, Json]) -> str:
        """Return a token that claims the ``none`` algorithm and carries no signature."""
        header: Json = {"alg": "none", "typ": "JWT"}
        return f"{self._encode(header)}.{self._encode(claims)}."

    def with_changed_claims(self, token: str, changes: dict[str, Json]) -> str:
        """Change claims in a real token but keep its header and signature.

        A server that does not check the signature would accept the result.
        """
        header, _, signature = token.split(".")
        claims = {**self.claims_of(token), **changes}
        return f"{header}.{self._encode(claims)}.{signature}"

    def signed_with(self, claims: dict[str, Json], key: str) -> str:
        """Return a token signed with a key, using HS256, as a weak secret would allow."""
        header: Json = {"alg": "HS256", "typ": "JWT"}
        signing_input = f"{self._encode(header)}.{self._encode(claims)}"
        signature = hmac.new(key.encode(), signing_input.encode(), hashlib.sha256).digest()
        return f"{signing_input}.{self._raw_encode(signature)}"

    def is_signed_with(self, token: str, key: str) -> bool:
        """Return whether an HS256 token's signature matches this key."""
        signing_input, _, signature = token.rpartition(".")
        expected = hmac.new(key.encode(), signing_input.encode(), hashlib.sha256).digest()
        return hmac.compare_digest(self._raw_encode(expected), signature)

    def claims_of(self, token: str) -> dict[str, Json]:
        """Return the claims carried in a token, without checking its signature."""
        payload = token.split(".")[1]
        data: object = json.loads(urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        return data if isinstance(data, dict) else {}

    @classmethod
    def _encode(cls, part: Json) -> str:
        return cls._raw_encode(json.dumps(part, separators=(",", ":")).encode())

    @staticmethod
    def _raw_encode(raw: bytes) -> str:
        return urlsafe_b64encode(raw).decode().rstrip("=")
