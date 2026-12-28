"""FastAPI integration: requests to a server that runs inside the test."""

from typing import Final

from fastapi import FastAPI
from fastapi.testclient import TestClient

from utilities.types.server import ServerRequest, ServerResponse

_ADDRESS: Final = "http://localhost"


class ServerClient:
    """Sends requests to a server without a network."""

    def __init__(self, app: FastAPI) -> None:
        self._client = TestClient(app, base_url=_ADDRESS, raise_server_exceptions=False)

    def send(self, request: ServerRequest) -> ServerResponse:
        """Send a request, signed in when it has a token."""
        headers = dict(request.headers)
        if request.token:
            headers["Authorization"] = f"Bearer {request.token}"
        answer = self._client.request(
            request.method,
            request.path,
            json=request.data if request.content is None else None,
            content=request.content,
            params=dict(request.params),
            headers=headers,
        )
        return ServerResponse(
            status=answer.status_code,
            url=str(answer.url),
            headers={name.lower(): value for name, value in answer.headers.items()},
            body=answer.text,
        )
