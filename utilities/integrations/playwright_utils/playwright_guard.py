"""Playwright integration: protection of a site against changes that a test did not intend."""

import re
from collections.abc import Collection
from contextlib import suppress
from urllib.parse import urlsplit

from playwright.sync_api import Error, Route

from resources.names import CLOUDFLARE_PATH, READING_METHODS
from src.shared.types.environment import Environment
from utilities.types.request import AllowedChange


class ChangeGuard:
    """Stops every request that could change something, on any host, unless it is allowed.

    An allowed request must match the whole address, so another path, a query or another host
    is stopped. Its redirects are stopped too: Playwright shows no redirected request to a
    guard, so this fetches the answer itself and never passes a redirect on to the browser.
    Cloudflare's own calls are allowed on the site's hosts, because the site never gets them.

    Not covered: a site that changes something on a GET, and WebSockets.
    """

    def __init__(self, environment: Environment, allowed: Collection[AllowedChange]) -> None:
        self._hosts = {
            urlsplit(url).hostname or "" for url in (environment.ui_url, environment.api_url) if url
        }
        self._allowed = [
            (change.method, re.compile(re.escape(environment.api_url) + change.path, re.IGNORECASE))
            for change in allowed
            if environment.api_url
        ]
        self.stopped: list[str] = []
        """Requests to the site itself that were stopped. Third parties, such as analytics, are
        stopped without a trace, because they say nothing about the test."""

    def decide(self, route: Route) -> None:
        """Pass a request on, or stop it."""
        request = route.request
        if request.method in READING_METHODS:
            route.fallback()
        elif self._is_allowed(request.method, request.url):
            self._send_without_redirect(route)
        else:
            self._stop(route)

    def _is_allowed(self, method: str, url: str) -> bool:
        parts = urlsplit(url)
        if parts.hostname in self._hosts and parts.path.startswith(CLOUDFLARE_PATH):
            return True
        return any(
            method == allowed and address.fullmatch(url) for allowed, address in self._allowed
        )

    def _send_without_redirect(self, route: Route) -> None:
        try:
            answer = route.fetch(max_redirects=0)
            if answer.status in range(300, 400):
                self._stop(route)
            else:
                route.fulfill(response=answer)
        except Error:
            # There was no answer, or the test ended before it came.
            with suppress(Error):
                route.abort()

    def _stop(self, route: Route) -> None:
        url = route.request.url
        host = urlsplit(url).hostname or ""
        if any(host == own or host.endswith(f".{own}") for own in self._hosts):
            self.stopped.append(f"{route.request.method} {url.partition('?')[0]}")
        route.abort()
