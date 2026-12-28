"""Network tests of the Toolshop home page."""

import pytest
from playwright.sync_api import Page, expect

from resources.names import UrlPattern
from resources.test_data.toolshop.home_page import (
    MOCKED_PRODUCT,
    MOCKED_SEARCH,
    SERVER_ERROR,
    search_result,
)
from resources.test_data.toolshop.products_page import MARKUP, SEARCH_TEXT
from src.frontend.pages.toolshop.home_page import HomePage
from utilities.network import mock_json


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-03")
def test_shop_lists_what_the_search_api_returns(page: Page, home_page: HomePage) -> None:
    mock_json(page, UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH)

    home_page.open()
    home_page.search(SEARCH_TEXT)

    expect(home_page.product_names).to_have_text([MOCKED_PRODUCT])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-07")
def test_search_works_again_after_a_server_error(page: Page, home_page: HomePage) -> None:
    mock_json(page, UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    home_page.open()
    with page.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
        home_page.search(SEARCH_TEXT)
    assert failed.value.status == 500

    mock_json(page, UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH)
    home_page.search(SEARCH_TEXT)

    expect(home_page.product_names).to_have_text([MOCKED_PRODUCT])


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-08")
def test_markup_in_a_product_name_is_shown_as_text(page: Page, home_page: HomePage) -> None:
    mock_json(page, UrlPattern.PRODUCT_SEARCH, search_result(MARKUP))

    home_page.open()
    home_page.search(SEARCH_TEXT)

    # Markup that the browser had run would no longer be part of the text.
    expect(home_page.product_names).to_have_text([MARKUP])
