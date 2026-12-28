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
from src.pages.toolshop_pages import ToolshopPages
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0002")
@pytest.mark.requirement("HOME-02")
def test_search_shows_only_matching_products(toolshop: ToolshopPages) -> None:
    toolshop.home.open()
    toolshop.home.search(SEARCH_TEXT)

    Verify.element(toolshop.home.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    known_product = toolshop.home.product_names.filter(has_text=KNOWN_PRODUCT)
    Verify.element(known_product, Check.KNOWN_PRODUCT).is_visible()
    other_products = toolshop.home.product_names.filter(has_not_text=MATCHING_NAME)
    Verify.element(other_products, Check.OTHER_PRODUCTS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0008")
@pytest.mark.requirement("HOME-05")
def test_shop_says_when_nothing_matches(network: BrowserNetwork, toolshop: ToolshopPages) -> None:
    toolshop.home.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as answer:
        toolshop.home.search(UNKNOWN_TEXT)

    # The shop shows the same message after a failure, so rule that out first.
    Verify.response(answer.value).has_status(200)
    Verify.element(toolshop.home.no_results, Check.NO_RESULTS).contains_text(NO_RESULTS)
    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0012")
@pytest.mark.requirement("HOME-09")
def test_markup_in_the_search_text_is_shown_as_text(toolshop: ToolshopPages) -> None:
    toolshop.home.open()
    toolshop.home.search(MARKUP)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.home.search_caption, Check.SEARCH_CAPTION).contains_text(MARKUP)


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0003")
@pytest.mark.requirement("HOME-03")
def test_shop_lists_what_the_search_api_returns(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())

    toolshop.home.open()
    toolshop.home.search(SEARCH_TEXT)

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0009")
@pytest.mark.requirement("HOME-07")
def test_search_works_again_after_a_server_error(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    toolshop.home.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
        toolshop.home.search(SEARCH_TEXT)
    Verify.response(failed.value).has_status(500)

    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    toolshop.home.search(SEARCH_TEXT)

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0010")
@pytest.mark.requirement("HOME-08")
def test_markup_in_a_product_name_is_shown_as_text(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_MARKUP.as_json())

    toolshop.home.open()
    toolshop.home.search(SEARCH_TEXT)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_MARKUP.names)
