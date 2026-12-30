"""Refuses unwanted requests, logs all, and adds headers that protect the browser."""

import time
from typing import Final

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from resources.messages import LogMessage, ServerMessage
from resources.names import ServerPath
from test_runner.server.request_limiter import RequestLimiter
from utilities.logger import Logger

HEADERS: Final = {
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000",
    "Vary": "Authorization",
    "X-Content-Type-Options": "nosniff",
}


class RequestGuard:
    """Refuses too many or too large requests before any other code sees them."""

    most_bytes = 200_000
    # A test run holds the results of many tests.
    most_run_bytes = 1_000_000
    longest_logged_path = 200
    first_server_error = 500

    def __init__(self, app: ASGIApp, limiter: RequestLimiter, address_header: str = "") -> None:
        self._app = app
        self._limiter = limiter
        self._address_header = address_header

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Answer one request."""
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        started = time.perf_counter()
        status = 0

        async def send_noting_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self._answer(scope, receive, send_noting_status)
        except Exception as error:
            # Only the kind of error, because its text can repeat what was sent.
            self._log(scope, started, status, type(error).__name__)
            raise
        self._log(scope, started, status)

    def _log(self, scope: Scope, started: float, status: int, problem: str = "") -> None:
        """Record a request, without its visitor, query, headers or body."""
        line = (LogMessage.FAILED if problem else LogMessage.ANSWERED).format(
            method=scope["method"],
            # Cut first: looking for secrets in a very long path would take too long.
            path=scope["path"][: self.longest_logged_path],
            status=status,
            duration=round((time.perf_counter() - started) * 1000),
            problem=problem,
        )
        if problem or status >= self.first_server_error:
            Logger.error(line)
        else:
            Logger.info(line)

    async def _answer(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Refuse a request, or pass it on."""

        async def send_protected(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in {**HEADERS, "Cache-Control": "no-store"}.items():
                    headers.setdefault(name, value)
            await send(message)

        address = self._address(scope)
        # For routes that have a limit of their own.
        visitor = self._limiter.network(address)
        scope["state"] = {**scope.get("state", {}), "visitor": visitor}
        if not self._limiter.allows(address, time.monotonic()):
            refusal = JSONResponse({"detail": ServerMessage.TOO_MANY}, 429, {"Retry-After": "60"})
            await refusal(scope, receive, send_protected)
            return
        adds_run = (scope["method"], scope["path"]) == ("POST", ServerPath.RUNS)
        body = await self._read(receive, self.most_run_bytes if adds_run else self.most_bytes)
        if body is None:
            refusal = JSONResponse({"detail": ServerMessage.TOO_LARGE}, 413)
            await refusal(scope, receive, send_protected)
            return
        await self._app(scope, self._replay(body, receive), send_protected)

    def _address(self, scope: Scope) -> str:
        if self._address_header:
            return Headers(scope=scope).get(self._address_header, "").partition(",")[0].strip()
        client = scope.get("client")
        return client[0] if client else ""

    async def _read(self, receive: Receive, most_bytes: int) -> bytes | None:
        """Return the whole body, or nothing once it is too large."""
        body = bytearray()
        while True:
            message = await receive()
            body += message.get("body", b"")
            if len(body) > most_bytes:
                return None
            if not message.get("more_body", False):
                return bytes(body)

    @staticmethod
    def _replay(body: bytes, receive: Receive) -> Receive:
        """Hand over the body once, and then whatever comes next."""
        waiting: list[Message] = [{"type": "http.request", "body": body, "more_body": False}]

        async def replay() -> Message:
            return waiting.pop() if waiting else await receive()

        return replay
