"""Playwright integration: requests to an API."""

from collections.abc import Mapping

from playwright.sync_api import APIRequestContext, Error

from resources.messages import Failure
from utilities.types.json import Json
from utilities.types.response import Response


class ApiClient:
    """Sends requests to one API. Errors never show the request's headers."""

    def __init__(self, request: APIRequestContext) -> None:
        self._request = request

    def get(
        self,
        path: str,
        params: Mapping[str, str | int] | None = None,
        token: str | None = None,
    ) -> Response:
        """Read something, signed in when a token is given."""
        return self._send("GET", path, params=params, token=token)

    def post(self, path: str, data: Json = None, token: str | None = None) -> Response:
        """Send data as JSON, signed in when a token is given."""
        return self._send("POST", path, data=data, token=token)

    def _send(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str | int] | None = None,
        data: Json = None,
        token: str | None = None,
    ) -> Response:
        """Send a request, and keep its headers out of the error if there is no answer."""
        headers = {"Authorization": f"Bearer {token}"} if token else None
        try:
            return self._request.fetch(
                path,
                method=method,
                params=dict(params) if params else None,
                headers=headers,
                data=data,
            )
        except Error as error:
            # Playwright lists the headers, with the token, after the first line.
            reason = error.message.partition("\n")[0]
        raise ConnectionError(Failure.NO_ANSWER.format(method=method, path=path, reason=reason))
