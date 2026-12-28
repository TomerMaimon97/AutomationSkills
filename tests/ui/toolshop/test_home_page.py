"""UI tests of the Toolshop home page."""

import pytest
from playwright.sync_api import Page, expect

from resources.names import UrlPattern
from resources.test_data.toolshop.home_page import NO_RESULTS
from resources.test_data.toolshop.products_page import (
    KNOWN_PRODUCT,
    MARKUP,
    MATCHING_NAME,
    SEARCH_TEXT,
    UNKNOWN_TEXT,
)
from src.frontend.pages.toolshop.home_page import HomePage
from utilities.verifications import ResponseVerifier


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0002")
@pytest.mark.requirement("HOME-02")
def test_search_shows_only_matching_products(home_page: HomePage) -> None:
    home_page.open()
    home_page.search(SEARCH_TEXT)

    expect(home_page.search_caption).to_contain_text(SEARCH_TEXT)
    expect(home_page.product_names.filter(has_text=KNOWN_PRODUCT)).to_be_visible()
    expect(home_page.product_names.filter(has_not_text=MATCHING_NAME)).to_have_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0008")
@pytest.mark.requirement("HOME-05")
def test_shop_says_when_nothing_matches(page: Page, home_page: HomePage) -> None:
    home_page.open()
    with page.expect_response(UrlPattern.PRODUCT_SEARCH) as answer:
        home_page.search(UNKNOWN_TEXT)

    # The shop shows the same message after a failure, so rule that out first.
    ResponseVerifier(answer.value).has_status(200)
    expect(home_page.no_results).to_contain_text(NO_RESULTS)
    expect(home_page.product_names).to_have_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0012")
@pytest.mark.requirement("HOME-09")
def test_markup_in_the_search_text_is_shown_as_text(home_page: HomePage) -> None:
    home_page.open()
    home_page.search(MARKUP)

    # Markup that the browser had run would no longer be part of the text.
    expect(home_page.search_caption).to_contain_text(MARKUP)
