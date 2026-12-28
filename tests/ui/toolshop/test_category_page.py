"""UI tests of the Toolshop category pages."""

from decimal import Decimal
from functools import partial

import pytest

from resources.messages import Check
from resources.names import Defect, UrlPattern
from resources.test_data.toolshop.category_page import (
    HAND_TOOLS,
    MOCKED_EMPTY_LIST,
    MOCKED_ROUND_PRICE,
    POWER_TOOLS,
    ROUND_PRICE,
    UNKNOWN_CATEGORY,
)
from resources.test_data.toolshop.home_page import NO_RESULTS
from resources.types.toolshop.category_page import ListChoice
from resources.types.toolshop.products_page import NO_FILTER, ProductSort
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.categories_page import MainCategory
from src.backend.types.toolshop.products_page import ListedPage
from src.components.money import Money
from src.pages.toolshop_pages import ToolshopPages
from tests.fixtures.shown_list import ShownList
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def hand_tools(toolshop: ToolshopPages, shown_list: ShownList) -> ToolshopPages:
    """Open Hand Tools, and verify that it has the three pages that the tests need."""
    listing = shown_list.after(
        lambda: toolshop.category.open_category(HAND_TOOLS), toolshop.category.product_names
    )
    Verify.value(listing.last_page >= 3, Check.ENOUGH_PAGES).equals(expected=True)
    return toolshop


def shown_prices(toolshop: ToolshopPages) -> list[Decimal]:
    """Return the prices on the page, and verify that they differ, so that an order shows."""
    prices = [Money.read(text) for text in toolshop.category.prices.texts]
    Verify.value(len(set(prices)), Check.DIFFERENT_PRICES).differs_from(0).differs_from(1)
    return prices


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0216")
def test_menu_opens_a_category_with_its_own_filter(
    toolshop: ToolshopPages,
    shown_list: ShownList,
    hand_tools_category: MainCategory,
) -> None:
    toolshop.home.open()

    listing = shown_list.after(
        lambda: toolshop.home.header.open_category(HAND_TOOLS), toolshop.category.product_names
    )

    Verify.page(toolshop.category.page).is_at(toolshop.category.path.format(slug=HAND_TOOLS))
    Verify.element(toolshop.category.heading, Check.HEADING).contains_text(hand_tools_category.name)
    Verify.page(toolshop.category.page).has_title_with(hand_tools_category.name)
    filters = toolshop.category.filters
    Verify.element(filters.main_categories, Check.MAIN_CATEGORIES).has_texts(
        [hand_tools_category.name]
    )
    Verify.element(filters.subcategories(0), Check.SUBCATEGORIES).has_texts(
        hand_tools_category.subcategory_names
    )
    subcategories = {category.id for category in hand_tools_category.sub_categories}
    Verify.items(listing.data).all_match(
        lambda product: product.category.id in subcategories, Check.IN_CATEGORY
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0217")
@pytest.mark.parametrize("choice", list(ListChoice))
def test_next_page_keeps_the_sorting_and_filters(
    hand_tools: ToolshopPages,
    shown_list: ShownList,
    hand_tools_category: MainCategory,
    choice: ListChoice,
) -> None:
    names, filters = hand_tools.category.product_names, hand_tools.category.filters

    if choice is ListChoice.SORTING:
        shown_list.after(lambda: filters.sort_by(ProductSort.PRICE_DOWN), names)
        first_prices = shown_prices(hand_tools)
        Verify.value(first_prices, Check.PRODUCT_PRICES).equals(sorted(first_prices, reverse=True))
        shown_list.after(lambda: hand_tools.category.pagination.open(2), names)
        second_prices = shown_prices(hand_tools)
        with KnownDefect(Defect.CATEGORY_NEXT_PAGE):
            Verify.items(second_prices).all_match(
                lambda price: price <= first_prices[-1], Check.NOT_ABOVE
            )
        return

    # The products of the one left out show whether the filter still applies.
    ticked = {category.id for category in hand_tools_category.sub_categories[1:]}
    for category_id in ticked:
        listing = shown_list.after(partial(filters.tick_category, category_id), names)
    Verify.value(listing.last_page, Check.ENOUGH_PAGES).differs_from(1)
    Verify.items(listing.data).all_match(
        lambda product: product.category.id in ticked, Check.IN_CATEGORY
    )
    second = shown_list.after(lambda: hand_tools.category.pagination.open(2), names)
    Verify.element(filters.ticked_categories, Check.TICKED_CATEGORIES).has_count(len(ticked))
    with KnownDefect(Defect.CATEGORY_NEXT_PAGE):
        Verify.items(second.data).all_match(
            lambda product: product.category.id in ticked, Check.IN_CATEGORY
        )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0218")
def test_sorting_a_category_returns_to_the_first_page(
    hand_tools: ToolshopPages, shown_list: ShownList, toolshop_api: ToolshopApi
) -> None:
    answer = toolshop_api.products.list_page(
        NO_FILTER, 1, sort=ProductSort.NAME_UP, main_category=HAND_TOOLS
    )
    expected = Verify.response(answer).has_status(200).fits(ListedPage)
    names, pagination = hand_tools.category.product_names, hand_tools.category.pagination
    third = shown_list.after(lambda: pagination.open(3), names)
    Verify.value(third.names, Check.PRODUCT_NAMES).differs_from(expected.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["3"])

    hand_tools.category.filters.sort_by(ProductSort.NAME_UP)

    Verify.element(names, Check.PRODUCT_NAMES).has_texts(expected.names)
    with KnownDefect(Defect.CATEGORY_SORTED_PAGE_BUTTONS):
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0219")
def test_another_category_opens_at_its_first_page(
    hand_tools: ToolshopPages,
    shown_list: ShownList,
    toolshop_api: ToolshopApi,
) -> None:
    answer = toolshop_api.products.list_page(NO_FILTER, 1, main_category=POWER_TOOLS)
    expected = Verify.response(answer).has_status(200).fits(ListedPage)
    Verify.value(expected.names, Check.PRODUCT_NAMES).differs_from([])
    names, header = hand_tools.category.product_names, hand_tools.category.header
    shown_list.after(lambda: hand_tools.category.pagination.open(3), names)

    shown_list.after(lambda: header.open_category(POWER_TOOLS), names)

    Verify.page(hand_tools.category.page).is_at(hand_tools.category.path.format(slug=POWER_TOOLS))
    with KnownDefect(Defect.CATEGORY_CARRIED_PAGE):
        Verify.element(names, Check.PRODUCT_NAMES).has_texts(expected.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0220")
def test_choices_on_screen_match_the_list_of_another_category(
    hand_tools: ToolshopPages,
    shown_list: ShownList,
) -> None:
    names, sort = hand_tools.category.product_names, hand_tools.category.filters.sort
    shown_list.after(lambda: hand_tools.category.filters.sort_by(ProductSort.PRICE_DOWN), names)
    Verify.element(sort, Check.SORT_BOX).has_value(ProductSort.PRICE_DOWN)

    shown_list.after(lambda: hand_tools.category.header.open_category(POWER_TOOLS), names)

    Verify.page(hand_tools.category.page).is_at(hand_tools.category.path.format(slug=POWER_TOOLS))
    prices = shown_prices(hand_tools)
    (chosen,) = sort.values
    Verify.items(["", ProductSort.PRICE_DOWN]).includes(chosen)
    # An empty box promises no order, so then any order is right.
    promised = sorted(prices, reverse=True) if chosen else prices
    with KnownDefect(Defect.CATEGORY_OLD_CHOICES):
        Verify.value(prices, Check.PRODUCT_PRICES).equals(promised)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0221")
def test_category_prices_have_two_decimals(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
) -> None:
    network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_ROUND_PRICE.as_json())

    toolshop.category.open_category(HAND_TOOLS)

    Verify.element(toolshop.category.product_names, Check.PRODUCT_NAMES).has_texts(
        MOCKED_ROUND_PRICE.names
    )
    with KnownDefect(Defect.CATEGORY_PRICE_DECIMALS):
        Verify.element(toolshop.category.prices, Check.PRODUCT_PRICES).has_texts([ROUND_PRICE])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0222")
@pytest.mark.parametrize("slug", [HAND_TOOLS, UNKNOWN_CATEGORY])
def test_category_says_when_there_are_no_products(
    network: BrowserNetwork, toolshop: ToolshopPages, slug: str
) -> None:
    if slug == HAND_TOOLS:
        toolshop.category.open_category(slug)
        toolshop.category.product_names.first.wait_for()
        network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_EMPTY_LIST.as_json())

    # The page says the same while a list is still loading, so wait for the answer first.
    with network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        if slug == HAND_TOOLS:
            toolshop.category.filters.tick_eco_friendly()
        else:
            toolshop.category.open_category(slug)

    listing = Verify.response(answer.value).has_status(200).fits(ListedPage)
    Verify.value(listing.total, Check.TOTAL).equals(0)
    Verify.element(toolshop.category.empty_message, Check.NO_RESULTS).has_texts([NO_RESULTS])
    Verify.element(toolshop.category.product_names, Check.PRODUCT_NAMES).has_count(0)
