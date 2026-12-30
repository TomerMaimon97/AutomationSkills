"""Pytest plugin that turns pytest-playwright's fixtures into our own classes."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import Page, Playwright

from resources.names import TEST_ID_ATTRIBUTE
from src.shared.types.environment import Environment
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.integrations.playwright_utils.playwright_connector import ApiConnector
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@pytest.fixture(scope="session")
def api_connector(playwright: Playwright) -> Iterator[ApiConnector]:
    """Open clients for APIs, and close them after the last test."""
    connector = ApiConnector(playwright)
    yield connector
    connector.close()


@pytest.fixture(scope="session")
def api(api_connector: ApiConnector, environment: Environment) -> ApiClient:
    """Send API requests to the chosen environment."""
    return api_connector.connect(environment.api_url)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, object]) -> dict[str, object]:
    """Keep service workers out of the browser: their requests would get past mocks and guards."""
    return {**browser_context_args, "service_workers": "block"}


@pytest.fixture
def browser_page(playwright: Playwright, page: Page) -> BrowserPage:
    """Return the test's browser tab."""
    playwright.selectors.set_test_id_attribute(TEST_ID_ATTRIBUTE)
    return BrowserPage(page)


@pytest.fixture
def axe_scanner(page: Page) -> AxeScanner:
    """Check the accessibility of the test's browser tab, which then shows no animations."""
    # A scan halfway through a fade would judge colours that nobody reads.
    page.emulate_media(reduced_motion="reduce")
    return AxeScanner(page)


@pytest.fixture
def network(page: Page) -> BrowserNetwork:
    """Control the network traffic of the test's browser tab."""
    return BrowserNetwork(page)
