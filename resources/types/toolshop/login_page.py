"""Made-up sessions for the login page."""

import json
from base64 import urlsafe_b64encode
from dataclasses import dataclass

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedSession:
    """A customer's session that no server knows. The shop does not check its signature."""

    expires_at: int

    @property
    def token(self) -> str:
        """The session's access token."""
        header: Json = {"alg": "HS256", "typ": "JWT"}
        payload: Json = {"role": "user", "exp": self.expires_at}
        return ".".join(self._encode(part) for part in (header, payload, "unsigned"))

    def as_json(self) -> Json:
        """Return the session as the API's answer to a renewal."""
        return {"access_token": self.token, "token_type": "bearer", "expires_in": 300}

    @staticmethod
    def _encode(part: Json) -> str:
        return urlsafe_b64encode(json.dumps(part).encode()).decode().rstrip("=")
