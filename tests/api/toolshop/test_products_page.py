"""API tests of the Toolshop products page."""

import pytest

from resources.test_data.toolshop.products_page import (
    HOSTILE_TEXTS,
    KNOWN_PRODUCT,
    MATCH_RULE,
    MATCHING_NAME,
    SEARCH_TEXT,
    TWO_WORD_NAME,
    TWO_WORD_RULE,
    TWO_WORD_TEXT,
    UNKNOWN_TEXT,
)
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.types.toolshop.products_page import ProductList
from utilities.verifications import ItemsVerifier, ResponseVerifier


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-01")
def test_search_returns_only_matching_products(products_page: ProductsPage) -> None:
    response = products_page.search(SEARCH_TEXT)

    names = [
        product.name
        for product in ResponseVerifier(response).has_status(200).fits(ProductList).data
    ]
    assert KNOWN_PRODUCT in names
    ItemsVerifier(names).all_match(lambda name: MATCHING_NAME.search(name) is not None, MATCH_RULE)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-01")
def test_search_ignores_upper_and_lower_case(products_page: ProductsPage) -> None:
    lower = ResponseVerifier(products_page.search(SEARCH_TEXT.lower())).fits(ProductList)
    upper = ResponseVerifier(products_page.search(SEARCH_TEXT.upper())).fits(ProductList)

    assert lower.data
    assert {product.id for product in upper.data} == {product.id for product in lower.data}


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-01")
def test_search_for_two_words_matches_the_whole_text(products_page: ProductsPage) -> None:
    response = products_page.search(TWO_WORD_TEXT)

    names = [
        product.name
        for product in ResponseVerifier(response).has_status(200).fits(ProductList).data
    ]
    ItemsVerifier(names).all_match(
        lambda name: TWO_WORD_NAME.search(name) is not None, TWO_WORD_RULE
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-04")
def test_search_without_a_match_returns_an_empty_list(products_page: ProductsPage) -> None:
    response = products_page.search(UNKNOWN_TEXT)

    products = ResponseVerifier(response).has_status(200).fits(ProductList)
    assert (products.total, products.data) == (0, [])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-06")
def test_page_after_the_last_is_empty_and_keeps_the_total(products_page: ProductsPage) -> None:
    first = ResponseVerifier(products_page.search(SEARCH_TEXT)).fits(ProductList)
    response = products_page.search(SEARCH_TEXT, page=first.last_page + 1)

    after_last = ResponseVerifier(response).has_status(200).fits(ProductList)
    assert first.total > 0
    assert (after_last.total, after_last.data) == (first.total, [])


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("products")
@pytest.mark.requirement("HOME-10")
@pytest.mark.parametrize("text", HOSTILE_TEXTS)
def test_search_treats_hostile_text_as_plain_text(products_page: ProductsPage, text: str) -> None:
    response = products_page.search(text)

    products = ResponseVerifier(response).has_status(200).fits(ProductList)
    assert (products.total, products.data) == (0, [])
