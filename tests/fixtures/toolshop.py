"""Fixtures for the Toolshop API and pages."""

from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from resources.names import TEST_ID_ATTRIBUTE
from src.backend.pages.toolshop.products_page import ProductsPage
from src.frontend.pages.toolshop.home_page import HomePage
from src.shared.types.environment import Environment


@pytest.fixture(scope="session")
def api(playwright: Playwright, environment: Environment) -> Iterator[APIRequestContext]:
    """Send API requests to the chosen environment."""
    context = playwright.request.new_context(base_url=environment.api_url)
    yield context
    context.dispose()


@pytest.fixture
def products_page(api: APIRequestContext) -> ProductsPage:
    """Return the API's products page."""
    return ProductsPage(api)


@pytest.fixture
def home_page(playwright: Playwright, page: Page) -> HomePage:
    """Return the shop's home page, not opened yet."""
    playwright.selectors.set_test_id_attribute(TEST_ID_ATTRIBUTE)
    return HomePage(page)
