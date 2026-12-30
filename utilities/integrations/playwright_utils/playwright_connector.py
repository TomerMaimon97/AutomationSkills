"""Playwright integration: opens clients for APIs."""

from playwright.sync_api import APIRequestContext, Playwright

from utilities.integrations.playwright_utils.playwright_api import ApiClient


class ApiConnector:
    """Opens a client for each address it gets, and closes them all at the end."""

    def __init__(self, playwright: Playwright) -> None:
        self._playwright = playwright
        self._contexts: list[APIRequestContext] = []

    def connect(self, url: str | None) -> ApiClient:
        """Return a client for the API at an address."""
        context = self._playwright.request.new_context(base_url=url)
        self._contexts.append(context)
        return ApiClient(context)

    def close(self) -> None:
        """Close every client."""
        for context in self._contexts:
            context.dispose()
