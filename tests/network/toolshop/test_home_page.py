"""Network tests of the Toolshop home page."""

import pytest
from playwright.sync_api import Page

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.home_page import MOCKED_MARKUP, MOCKED_SEARCH, SERVER_ERROR
from resources.test_data.toolshop.products_page import SEARCH_TEXT
from src.frontend.pages.toolshop.home_page import HomePage
from utilities.network import BrowserNetwork
from utilities.verifications import ElementVerifier, ResponseVerifier


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0003")
@pytest.mark.requirement("HOME-03")
def test_shop_lists_what_the_search_api_returns(
    network: BrowserNetwork, home_page: HomePage
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())

    home_page.open()
    home_page.search(SEARCH_TEXT)

    ElementVerifier(home_page.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0009")
@pytest.mark.requirement("HOME-07")
def test_search_works_again_after_a_server_error(
    page: Page, network: BrowserNetwork, home_page: HomePage
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    home_page.open()
    with page.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
        home_page.search(SEARCH_TEXT)
    ResponseVerifier(failed.value).has_status(500)

    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    home_page.search(SEARCH_TEXT)

    ElementVerifier(home_page.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0010")
@pytest.mark.requirement("HOME-08")
def test_markup_in_a_product_name_is_shown_as_text(
    network: BrowserNetwork, home_page: HomePage
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_MARKUP.as_json())

    home_page.open()
    home_page.search(SEARCH_TEXT)

    # Markup that the browser had run would no longer be part of the text.
    ElementVerifier(home_page.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_MARKUP.names)
