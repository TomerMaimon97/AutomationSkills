"""Verifies requests that the browser sent."""

from typing import Self

from resources.messages import Check
from utilities.types.request import Request
from utilities.verifications.value_verifier import ValueVerifier


class RequestVerifier:
    """Verifies one request that the browser sent. Failures never show its headers.

    Example:
        Verify.request(request.value).carries_token(token)
    """

    def __init__(self, request: Request) -> None:
        self._request = request

    def carries_token(self, token: str) -> Self:
        """Verify that the request is signed in with this token."""
        # Compared here: pytest prints the arguments of the function that fails.
        is_sent = self._request.headers.get("authorization") == f"Bearer {token}"
        ValueVerifier(is_sent, Check.SESSION_SENT).equals(expected=True)
        return self
