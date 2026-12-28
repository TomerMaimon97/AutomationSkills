"""API tests of the Toolshop products page."""

import pytest

from resources.test_data.toolshop.products_page import (
    KNOWN_PRODUCT,
    MATCH_RULE,
    MATCHING_NAME,
    SEARCH_TEXT,
)
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.types.toolshop.products_page import ProductList
from utilities.verifications import verify_each, verify_model, verify_status


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-01")
def test_search_returns_only_matching_products(products_page: ProductsPage) -> None:
    response = products_page.search(SEARCH_TEXT)

    verify_status(response, 200)
    names = [product.name for product in verify_model(ProductList, response.json()).data]
    assert KNOWN_PRODUCT in names
    verify_each(names, lambda name: MATCHING_NAME.search(name) is not None, MATCH_RULE)
