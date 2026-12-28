"""UI tests of the Toolshop home page."""

import pytest
from playwright.sync_api import expect

from resources.test_data.toolshop.products_page import KNOWN_PRODUCT, MATCHING_NAME, SEARCH_TEXT
from src.frontend.pages.toolshop.home_page import HomePage


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-02")
def test_search_shows_only_matching_products(home_page: HomePage) -> None:
    home_page.open()
    home_page.search(SEARCH_TEXT)

    expect(home_page.search_caption).to_contain_text(SEARCH_TEXT)
    expect(home_page.product_names.filter(has_text=KNOWN_PRODUCT)).to_be_visible()
    expect(home_page.product_names.filter(has_not_text=MATCHING_NAME)).to_have_count(0)
