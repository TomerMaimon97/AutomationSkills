"""Network tests of the Toolshop home page."""

import pytest
from playwright.sync_api import Page, expect

from resources.names import UrlPattern
from resources.test_data.toolshop.home_page import MOCKED_PRODUCT, MOCKED_SEARCH
from resources.test_data.toolshop.products_page import SEARCH_TEXT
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
