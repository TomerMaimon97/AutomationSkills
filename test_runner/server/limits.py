"""Limits on what one visitor can send, and headers that protect the browser."""

import ipaddress
import time
from collections import Counter
from collections.abc import Callable
from typing import Final

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from resources.messages import ServerMessage

HEADERS: Final = {
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000",
    "Vary": "Authorization",
    "X-Content-Type-Options": "nosniff",
}


class RequestLimiter:
    """Counts the requests of each address, and forgets them every minute.

    Each copy of the server counts for itself. The limit of the network in front of
    it covers all copies; this one still holds when that is missing.
    """

    seconds = 60
    most_addresses = 10_000

    def __init__(self, most: int = 120, clock: Callable[[], float] = time.monotonic) -> None:
        self._most = most
        self._clock = clock
        self._started = clock()
        self._counts: Counter[str] = Counter()

    def allows(self, address: str) -> bool:
        """Count one request, and return whether it is within the limit."""
        now = self._clock()
        # Forgetting early when there are too many addresses keeps the memory small.
        if now - self._started >= self.seconds or len(self._counts) >= self.most_addresses:
            self._counts.clear()
            self._started = now
        self._counts[self._network(address)] += 1
        return self._counts[self._network(address)] <= self._most

    @staticmethod
    def _network(address: str) -> str:
        """Count a whole IPv6 network as one, because one person can use all of it."""
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError:
            return ""
        if parsed.version == 4:  # noqa: PLR2004
            return address
        return str(ipaddress.ip_network((address, 64), strict=False))


class RequestGuard:
    """Refuses too many or too large requests before any other code sees them."""

    most_bytes = 200_000

    def __init__(self, app: ASGIApp, limiter: RequestLimiter, address_header: str = "") -> None:
        self._app = app
        self._limiter = limiter
        self._address_header = address_header

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Answer one request."""
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        async def send_protected(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in {**HEADERS, "Cache-Control": "no-store"}.items():
                    headers.setdefault(name, value)
            await send(message)

        if not self._limiter.allows(self._address(scope)):
            refusal = JSONResponse({"detail": ServerMessage.TOO_MANY}, 429, {"Retry-After": "60"})
            await refusal(scope, receive, send_protected)
            return
        body = await self._read(receive)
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

    async def _read(self, receive: Receive) -> bytes | None:
        """Return the whole body, or nothing once it is too large."""
        body = bytearray()
        while True:
            message = await receive()
            body += message.get("body", b"")
            if len(body) > self.most_bytes:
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
