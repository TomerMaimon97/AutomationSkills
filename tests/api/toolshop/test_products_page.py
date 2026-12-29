"""API tests of the Toolshop products page."""

import pytest

from resources.messages import Check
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
from resources.types.toolshop.products_page import HostileText
from src.backend.types.toolshop.products_page import ProductList
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0001")
def test_search_returns_only_matching_products(toolshop: ToolshopManager) -> None:
    """A search returns the known product, and only products with a matching name."""
    response = toolshop.api.products.search(SEARCH_TEXT)

    names = [
        product.name for product in Verify.response(response).has_status(200).fits(ProductList).data
    ]
    Verify.items(names).includes(KNOWN_PRODUCT).all_match(
        lambda name: MATCHING_NAME.search(name) is not None, MATCH_RULE
    )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0004")
def test_search_ignores_upper_and_lower_case(toolshop: ToolshopManager) -> None:
    """A search finds the same products in upper and in lower case."""
    lower = Verify.response(toolshop.api.products.search(SEARCH_TEXT.lower())).fits(ProductList)
    upper = Verify.response(toolshop.api.products.search(SEARCH_TEXT.upper())).fits(ProductList)

    Verify.value(lower.data, Check.PRODUCTS).differs_from([])
    Verify.value({product.id for product in upper.data}, Check.PRODUCT_IDS).equals(
        {product.id for product in lower.data}
    )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0005")
def test_search_for_two_words_matches_the_whole_text(toolshop: ToolshopManager) -> None:
    """A search for two words finds only names that match the whole text."""
    response = toolshop.api.products.search(TWO_WORD_TEXT)

    names = [
        product.name for product in Verify.response(response).has_status(200).fits(ProductList).data
    ]
    Verify.items(names).all_match(
        lambda name: TWO_WORD_NAME.search(name) is not None, TWO_WORD_RULE
    )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0006")
def test_search_without_a_match_returns_an_empty_list(toolshop: ToolshopManager) -> None:
    """A search that matches nothing succeeds, with an empty list."""
    response = toolshop.api.products.search(UNKNOWN_TEXT)

    products = Verify.response(response).has_status(200).fits(ProductList)
    Verify.value(products.total, Check.TOTAL).equals(0)
    Verify.value(products.data, Check.PRODUCTS).equals([])


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0007")
def test_page_after_the_last_is_empty_and_keeps_the_total(toolshop: ToolshopManager) -> None:
    """The page after the last one is empty, and still reports the right total."""
    first = Verify.response(toolshop.api.products.search(SEARCH_TEXT)).fits(ProductList)
    response = toolshop.api.products.search(SEARCH_TEXT, page=first.last_page + 1)

    after_last = Verify.response(response).has_status(200).fits(ProductList)
    Verify.value(first.total, Check.TOTAL).differs_from(0)
    Verify.value(after_last.total, Check.TOTAL).equals(first.total)
    Verify.value(after_last.data, Check.PRODUCTS).equals([])


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0011")
@pytest.mark.parametrize("hostile", HOSTILE_TEXTS, ids=[case.name for case in HOSTILE_TEXTS])
def test_search_treats_hostile_text_as_plain_text(
    toolshop: ToolshopManager, hostile: HostileText
) -> None:
    """Attack-style text is searched for as plain text, and finds nothing."""
    response = toolshop.api.products.search(hostile.text)

    products = Verify.response(response).has_status(200).fits(ProductList)
    Verify.value(products.total, Check.TOTAL).equals(0)
    Verify.value(products.data, Check.PRODUCTS).equals([])
