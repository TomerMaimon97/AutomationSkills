"""Playwright integration: requests to an API."""

import time
from collections.abc import Mapping
from typing import NoReturn

from playwright.sync_api import APIRequestContext, Error, FilePayload

from resources.messages import Failure, LogMessage
from utilities.logger import Logger
from utilities.types.json import Json
from utilities.types.response import Response
from utilities.types.upload import Upload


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

    def post_file(self, path: str, file: Upload, token: str | None = None) -> Response:
        """Send a file in the form field ``file``, signed in when a token is given."""
        return self._send("POST", path, data=file, token=token)

    def put(self, path: str, data: Json = None, token: str | None = None) -> Response:
        """Replace something, signed in when a token is given."""
        return self._send("PUT", path, data=data, token=token)

    def patch(self, path: str, data: Json = None, token: str | None = None) -> Response:
        """Change parts of something, signed in when a token is given."""
        return self._send("PATCH", path, data=data, token=token)

    def delete(self, path: str, token: str | None = None) -> Response:
        """Delete something, signed in when a token is given."""
        return self._send("DELETE", path, token=token)

    def _send(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str | int] | None = None,
        data: Json | Upload = None,
        token: str | None = None,
    ) -> Response:
        """Send a request, and keep its headers out of the error if there is no answer."""
        # Without this the shop answers wrong input with a redirect instead of the errors.
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        form: dict[str, str | float | bool | bytes | FilePayload] | None = None
        if isinstance(data, Upload):
            form = {
                "file": FilePayload(name=data.name, mimeType=data.media_type, buffer=data.content)
            }
            data = None
        started = time.perf_counter()
        try:
            response = self._request.fetch(
                path,
                method=method,
                params=dict(params) if params else None,
                headers=headers,
                data=data,
                multipart=form,
            )
        except Error as error:
            # Playwright lists the headers, with the token, after the first line.
            reason = error.message.partition("\n")[0]
        else:
            duration = round((time.perf_counter() - started) * 1000)
            Logger.info(
                LogMessage.ANSWERED.format(
                    method=method, path=path, status=response.status, duration=duration
                )
            )
            return response
        duration = round((time.perf_counter() - started) * 1000)
        Logger.error(
            LogMessage.FAILED.format(method=method, path=path, duration=duration, problem=reason)
        )
        return self._fail(method, path, reason)

    @staticmethod
    def _fail(method: str, path: str, reason: str) -> NoReturn:
        """Raise apart from the request: pytest prints the arguments of the failing function."""
        raise ConnectionError(Failure.NO_ANSWER.format(method=method, path=path, reason=reason))
