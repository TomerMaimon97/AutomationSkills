"""UI tests of the Toolshop home page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.home_page import (
    MOCKED_MARKUP,
    MOCKED_SEARCH,
    NO_RESULTS,
    SERVER_ERROR,
)
from resources.test_data.toolshop.products_page import (
    KNOWN_PRODUCT,
    MARKUP,
    MATCHING_NAME,
    SEARCH_TEXT,
    UNKNOWN_TEXT,
)
from src.frontend.pages.toolshop.home_page import HomePage
from utilities.integrations.playwright_utils.playwright_browser import BrowserNetwork
from utilities.verifications import ElementVerifier, ResponseVerifier


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0002")
@pytest.mark.requirement("HOME-02")
def test_search_shows_only_matching_products(home_page: HomePage) -> None:
    home_page.open()
    home_page.search(SEARCH_TEXT)

    ElementVerifier(home_page.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    known_product = home_page.product_names.filter(has_text=KNOWN_PRODUCT)
    ElementVerifier(known_product, Check.KNOWN_PRODUCT).is_visible()
    other_products = home_page.product_names.filter(has_not_text=MATCHING_NAME)
    ElementVerifier(other_products, Check.OTHER_PRODUCTS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0008")
@pytest.mark.requirement("HOME-05")
def test_shop_says_when_nothing_matches(network: BrowserNetwork, home_page: HomePage) -> None:
    home_page.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as answer:
        home_page.search(UNKNOWN_TEXT)

    # The shop shows the same message after a failure, so rule that out first.
    ResponseVerifier(answer.value).has_status(200)
    ElementVerifier(home_page.no_results, Check.NO_RESULTS).contains_text(NO_RESULTS)
    ElementVerifier(home_page.product_names, Check.PRODUCT_NAMES).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0012")
@pytest.mark.requirement("HOME-09")
def test_markup_in_the_search_text_is_shown_as_text(home_page: HomePage) -> None:
    home_page.open()
    home_page.search(MARKUP)

    # Markup that the browser had run would no longer be part of the text.
    ElementVerifier(home_page.search_caption, Check.SEARCH_CAPTION).contains_text(MARKUP)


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
    network: BrowserNetwork, home_page: HomePage
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    home_page.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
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
