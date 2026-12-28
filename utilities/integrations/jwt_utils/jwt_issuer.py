"""JWT integration: issues tokens for tests and for signing in on this computer."""

import time

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

from utilities.integrations.jwt_utils.jwt_verifier import JwtVerifier


class JwtIssuer:
    """Issues tokens with a key that exists only as long as this object."""

    key_id = "local"
    algorithm = "ES256"

    def __init__(self, issuer: str, audience: str) -> None:
        self._issuer = issuer
        self._audience = audience
        self._key = ec.generate_private_key(ec.SECP256R1())

    def token(self, user_id: str, *, seconds: int = 3600) -> str:
        """Issue a token that is valid for this long. A negative time has already passed."""
        now = int(time.time())
        claims = {
            "sub": user_id,
            "iss": self._issuer,
            "aud": self._audience,
            "iat": now,
            "exp": now + seconds,
        }
        return jwt.encode(claims, self._key, self.algorithm, headers={"kid": self.key_id})

    def verifier(self) -> JwtVerifier:
        """Return a verifier that accepts only this issuer's tokens."""
        public = jwt.PyJWK(
            {
                **jwt.algorithms.ECAlgorithm.to_jwk(self._key.public_key(), as_dict=True),
                "kid": self.key_id,
                "alg": self.algorithm,
            }
        )

        def find_key(key_id: str) -> jwt.PyJWK:
            if key_id != self.key_id:
                raise jwt.PyJWKClientError
            return public

        return JwtVerifier(self._issuer, self._audience, find_key)
