"""Fixtures for the browser's network traffic."""

import pytest
from playwright.sync_api import Page

from utilities.network import BrowserNetwork


@pytest.fixture
def network(page: Page) -> BrowserNetwork:
    """Control the network traffic of the test's page."""
    return BrowserNetwork(page)
