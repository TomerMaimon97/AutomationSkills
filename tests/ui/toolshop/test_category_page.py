"""UI tests of the Toolshop category pages."""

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
from src.backend.types.toolshop.categories_page import MainCategory
from src.backend.types.toolshop.products_page import ListedPage
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def hand_tools(toolshop: ToolshopManager) -> ToolshopManager:
    """Open Hand Tools, and verify that it has the three pages that the tests need."""
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.category.open_category(HAND_TOOLS)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.category.product_names)
    Verify.value(listing.last_page >= 3, Check.ENOUGH_PAGES).equals(expected=True)
    return toolshop


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0216")
def test_menu_opens_a_category_with_its_own_filter(
    toolshop: ToolshopManager, hand_tools_category: MainCategory
) -> None:
    """A category chosen in the menu shows its own name, filter and products.

    Flow: choose Hand Tools in the menu, then check the address, heading, title, filter and list.
    """
    toolshop.ui.home.open()

    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.header.open_category(HAND_TOOLS)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.category.product_names)

    Verify.page(toolshop.ui.category.page).is_at(toolshop.ui.category.path.format(slug=HAND_TOOLS))
    Verify.element(toolshop.ui.category.heading, Check.HEADING).contains_text(
        hand_tools_category.name
    )
    Verify.page(toolshop.ui.category.page).has_title_with(hand_tools_category.name)

    # The filter offers only this category and its subcategories.
    filters = toolshop.ui.category.filters
    Verify.element(filters.main_categories, Check.MAIN_CATEGORIES).has_texts(
        [hand_tools_category.name]
    )
    Verify.element(filters.subcategories(0), Check.SUBCATEGORIES).has_texts(
        hand_tools_category.subcategory_names
    )

    # Every listed product belongs to one of those subcategories.
    subcategories = {category.id for category in hand_tools_category.sub_categories}
    Verify.items([product.category.id for product in listing.data]).all_in(
        subcategories, Check.IN_CATEGORY
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0217")
@pytest.mark.parametrize("choice", list(ListChoice))
def test_next_page_keeps_the_sorting_and_filters(
    hand_tools: ToolshopManager, hand_tools_category: MainCategory, choice: ListChoice
) -> None:
    """The second page of a category keeps the chosen sorting or filter.

    Flow: sort by price or tick subcategories, check the first page, then check that the second
    page follows the same choice.
    """
    category = hand_tools.ui.category
    names, filters = category.product_names, category.filters

    if choice is ListChoice.SORTING:
        with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            filters.sort_by(ProductSort.PRICE_DOWN)
        hand_tools.shown_list.read(answer.value, names)
        first_prices = category.amounts
        Verify.value(len(set(first_prices)) > 1, Check.DIFFERENT_PRICES).equals(expected=True)
        Verify.value(first_prices, Check.PRODUCT_PRICES).equals(sorted(first_prices, reverse=True))

        with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            category.pagination.open(2)
        hand_tools.shown_list.read(answer.value, names)
        second_prices = category.amounts
        Verify.value(len(set(second_prices)) > 1, Check.DIFFERENT_PRICES).equals(expected=True)

        # The highest price comes first, so page 2 may not cost more than the end of page 1.
        too_high = [price for price in second_prices if price > first_prices[-1]]
        # Known bug: the next page drops the choice, although it stays chosen on screen.
        with KnownDefect(Defect.CATEGORY_NEXT_PAGE):
            Verify.value(too_high, Check.NOT_ABOVE).equals([])
    else:
        # The products of the one left out show whether the filter still applies.
        ticked = {subcategory.id for subcategory in hand_tools_category.sub_categories[1:]}
        for category_id in ticked:
            with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
                filters.tick_category(category_id)
            listing = hand_tools.shown_list.read(answer.value, names)

        # The filter works on the first page, and leaves a second page to open.
        Verify.value(listing.last_page, Check.ENOUGH_PAGES).differs_from(1)
        Verify.items([item.category.id for item in listing.data]).all_in(ticked, Check.IN_CATEGORY)

        with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            category.pagination.open(2)
        second = hand_tools.shown_list.read(answer.value, names)
        Verify.element(filters.ticked_categories, Check.TICKED_CATEGORIES).has_count(len(ticked))
        # The same bug, seen with filters.
        with KnownDefect(Defect.CATEGORY_NEXT_PAGE):
            shown = [item.category.id for item in second.data]
            Verify.items(shown).all_in(ticked, Check.IN_CATEGORY)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0218")
def test_sorting_a_category_returns_to_the_first_page(hand_tools: ToolshopManager) -> None:
    """Sorting a category from a later page shows the first page of the sorted list.

    Flow: ask the API for the expected list, open page 3, sort by name, compare.
    """
    # The API's first page, sorted by name, is what the shop must show.
    first_page = hand_tools.api.products.list_page(
        NO_FILTER, 1, sort=ProductSort.NAME_UP, main_category=HAND_TOOLS
    )
    expected = Verify.response(first_page).has_status(200).fits(ListedPage)
    names, pagination = hand_tools.ui.category.product_names, hand_tools.ui.category.pagination

    with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        pagination.open(3)
    third = hand_tools.shown_list.read(answer.value, names)
    Verify.value(third.names, Check.PRODUCT_NAMES).differs_from(expected.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["3"])

    hand_tools.ui.category.filters.sort_by(ProductSort.NAME_UP)

    Verify.element(names, Check.PRODUCT_NAMES).has_texts(expected.names)
    # Known bug: the products are right, but the page buttons still show page 3.
    with KnownDefect(Defect.CATEGORY_SORTED_PAGE_BUTTONS):
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0219")
def test_another_category_opens_at_its_first_page(hand_tools: ToolshopManager) -> None:
    """Another category opens at its first page, whatever page the last one was on.

    Flow: open page 3 of Hand Tools, choose Power Tools in the menu, then compare the list with
    the API's first page.
    """
    first_page = hand_tools.api.products.list_page(NO_FILTER, 1, main_category=POWER_TOOLS)
    expected = Verify.response(first_page).has_status(200).fits(ListedPage)
    Verify.value(expected.names, Check.PRODUCT_NAMES).differs_from([])
    names, header = hand_tools.ui.category.product_names, hand_tools.ui.category.header

    with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        hand_tools.ui.category.pagination.open(3)
    hand_tools.shown_list.read(answer.value, names)

    with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        header.open_category(POWER_TOOLS)
    hand_tools.shown_list.read(answer.value, names)

    Verify.page(hand_tools.ui.category.page).is_at(
        hand_tools.ui.category.path.format(slug=POWER_TOOLS)
    )
    # Known bug: the page number of the old category is carried over.
    with KnownDefect(Defect.CATEGORY_CARRIED_PAGE):
        Verify.element(names, Check.PRODUCT_NAMES).has_texts(expected.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0220")
def test_choices_on_screen_match_the_list_of_another_category(hand_tools: ToolshopManager) -> None:
    """After changing category, the sort box and the order of the list agree.

    Flow: sort Hand Tools by price, choose Power Tools, then compare the sort box with the prices.
    """
    names, sort = hand_tools.ui.category.product_names, hand_tools.ui.category.filters.sort
    with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        hand_tools.ui.category.filters.sort_by(ProductSort.PRICE_DOWN)
    hand_tools.shown_list.read(answer.value, names)
    Verify.element(sort, Check.SORT_BOX).has_value(ProductSort.PRICE_DOWN)

    with hand_tools.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        hand_tools.ui.category.header.open_category(POWER_TOOLS)
    hand_tools.shown_list.read(answer.value, names)

    Verify.page(hand_tools.ui.category.page).is_at(
        hand_tools.ui.category.path.format(slug=POWER_TOOLS)
    )
    # With equal prices, any order would pass.
    prices = hand_tools.ui.category.amounts
    Verify.value(len(set(prices)) > 1, Check.DIFFERENT_PRICES).equals(expected=True)

    # The shop may keep the sorting or clear it, as long as the box tells the truth.
    (chosen,) = sort.values
    Verify.items(["", ProductSort.PRICE_DOWN]).includes(chosen)
    # An empty box promises no order, so then any order is right.
    promised = sorted(prices, reverse=True) if chosen else prices
    # Known bug: the box keeps the old choice, but the list does not follow it.
    with KnownDefect(Defect.CATEGORY_OLD_CHOICES):
        Verify.value(prices, Check.PRODUCT_PRICES).equals(promised)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0221")
def test_category_prices_have_two_decimals(toolshop: ToolshopManager) -> None:
    """A round price is shown with two decimals on a category page."""
    # A made-up product, because the real ones may not have a round price.
    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_ROUND_PRICE.as_json())

    toolshop.ui.category.open_category(HAND_TOOLS)

    Verify.element(toolshop.ui.category.product_names, Check.PRODUCT_NAMES).has_texts(
        MOCKED_ROUND_PRICE.names
    )
    # Known bug: the price loses its last zero.
    with KnownDefect(Defect.CATEGORY_PRICE_DECIMALS):
        Verify.element(toolshop.ui.category.prices, Check.PRODUCT_PRICES).has_texts([ROUND_PRICE])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0222")
@pytest.mark.parametrize("slug", [HAND_TOOLS, UNKNOWN_CATEGORY])
def test_category_says_when_there_are_no_products(toolshop: ToolshopManager, slug: str) -> None:
    """A category without products says so, after a filter or for an unknown category.

    Flow: get an empty list, by a filter with a mocked answer or an unknown address, and check
    the message.
    """
    if slug == HAND_TOOLS:
        # Hand Tools has products, so load it first and mock only the filtered list.
        toolshop.ui.category.open_category(slug)
        toolshop.ui.category.product_names.first.wait_for()
        toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_EMPTY_LIST.as_json())
        with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            toolshop.ui.category.filters.tick_eco_friendly()
    else:
        with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
            toolshop.ui.category.open_category(slug)

    # The page says the same while a list is still loading, so check the answer first.
    listing = Verify.response(answer.value).has_status(200).fits(ListedPage)
    Verify.value(listing.total, Check.TOTAL).equals(0)
    Verify.element(toolshop.ui.category.empty_message, Check.NO_RESULTS).has_texts([NO_RESULTS])
    Verify.element(toolshop.ui.category.product_names, Check.PRODUCT_NAMES).has_count(0)
