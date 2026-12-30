"""UI tests of the Toolshop home page."""

from decimal import Decimal

import pytest

from resources.messages import Check
from resources.names import ApiPath, Defect, Key, UrlPattern
from resources.test_data.toolshop.home_page import (
    MOCKED_LATE_LIST,
    MOCKED_MARKUP,
    MOCKED_PAGES,
    MOCKED_SEARCH,
    NO_RESULTS,
    SERVER_ERROR,
    SLIDER_VALUE,
    STARTING_FILTER,
    STARTING_PRICES,
)
from resources.test_data.toolshop.products_page import (
    KNOWN_PRODUCT,
    MARKUP,
    MATCHING_NAME,
    SEARCH_TEXT,
    UNKNOWN_TEXT,
)
from resources.types.toolshop.products_page import PriceRange, ProductSort
from src.backend.types.toolshop.categories_page import MainCategory
from src.backend.types.toolshop.products_page import ListedPage
from src.components.money import Money
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0002")
def test_search_shows_only_matching_products(toolshop: ToolshopManager) -> None:
    """A search shows the matching products and no others.

    Flow: search while the traffic is captured, check that it was asked once, then check the names.
    """
    toolshop.ui.home.open()
    with toolshop.network.capture(toolshop.environment.api_url or "") as traffic:
        toolshop.ui.home.search(SEARCH_TEXT)
        Verify.element(toolshop.ui.home.search_results, Check.SEARCH_RESULTS).is_visible()

    # Shops differ in the method they search with, so only the number and the answers count.
    answers = [exchange.status for exchange in traffic if exchange.path == ApiPath.PRODUCT_SEARCH]
    Verify.value(answers, Check.SEARCH_ANSWERS).equals([200])
    Verify.element(toolshop.ui.home.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    known_product = toolshop.ui.home.product_names.filter(has_text=KNOWN_PRODUCT)
    Verify.element(known_product, Check.KNOWN_PRODUCT).is_visible()
    other_products = toolshop.ui.home.product_names.filter(has_not_text=MATCHING_NAME)
    Verify.element(other_products, Check.OTHER_PRODUCTS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0008")
def test_shop_says_when_nothing_matches(toolshop: ToolshopManager) -> None:
    """A search without results says so, and lists no products."""
    toolshop.ui.home.open()
    with toolshop.network.expect_response(UrlPattern.PRODUCT_SEARCH) as answer:
        toolshop.ui.home.search(UNKNOWN_TEXT)

    # The shop shows the same message after a failure, so rule that out first.
    Verify.response(answer.value).has_status(200)
    Verify.element(toolshop.ui.home.no_results, Check.NO_RESULTS).contains_text(NO_RESULTS)
    Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0012")
def test_markup_in_the_search_text_is_shown_as_text(toolshop: ToolshopManager) -> None:
    """Markup in the search text is shown as text, and the browser does not run it."""
    toolshop.ui.home.open()
    toolshop.ui.home.search(MARKUP)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.ui.home.search_caption, Check.SEARCH_CAPTION).contains_text(MARKUP)


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0003")
def test_shop_lists_what_the_search_api_returns(toolshop: ToolshopManager) -> None:
    """The shop lists exactly the products in the answer of the search API."""
    toolshop.network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())

    toolshop.ui.home.open()
    toolshop.ui.home.search(SEARCH_TEXT)

    Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES).has_texts(
        MOCKED_SEARCH.names
    )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0009")
def test_search_works_again_after_a_server_error(toolshop: ToolshopManager) -> None:
    """After a failed search, the next one works again.

    Flow: mock an error and search, then mock products and repeat the search.
    """
    toolshop.network.mock_json(UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    toolshop.ui.home.open()
    with toolshop.network.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
        toolshop.ui.home.search(SEARCH_TEXT)
    Verify.response(failed.value).has_status(500)

    toolshop.network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    toolshop.ui.home.search(SEARCH_TEXT)

    Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES).has_texts(
        MOCKED_SEARCH.names
    )


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0010")
def test_markup_in_a_product_name_is_shown_as_text(toolshop: ToolshopManager) -> None:
    """Markup in a product name is shown as text, and the browser does not run it."""
    toolshop.network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_MARKUP.as_json())

    toolshop.ui.home.open()
    toolshop.ui.home.search(SEARCH_TEXT)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES).has_texts(
        MOCKED_MARKUP.names
    )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0205")
def test_main_category_ticks_all_of_its_subcategories(
    toolshop: ToolshopManager, hand_tools_category: MainCategory
) -> None:
    """Ticking a main category also ticks its subcategories, and lists only their products.

    Flow: tick Hand Tools, then check the ticked boxes and the products in the answer.
    """
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.open()
    full = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)
    subcategories = {category.id for category in hand_tools_category.sub_categories}

    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.filters.tick_category(hand_tools_category.id)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)

    ticked = toolshop.ui.home.filters.ticked_categories
    Verify.element(ticked, Check.TICKED_CATEGORIES).has_count(len(subcategories) + 1)
    Verify.value(set(ticked.values), Check.TICKED_CATEGORIES).equals(
        {str(category_id) for category_id in (hand_tools_category.id, *subcategories)}
    )
    Verify.items([product.category.id for product in listing.data]).all_in(
        subcategories, Check.IN_CATEGORY
    )
    # The filter must have changed the list, or it would prove nothing.
    Verify.value(listing.total, Check.TOTAL).differs_from(full.total)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0206")
def test_sorting_returns_to_the_first_page(toolshop: ToolshopManager) -> None:
    """Sorting from the last page shows the first page of the sorted list.

    Flow: ask the API for the expected list, open the last page, sort by name, compare.
    """
    # The API's first page, sorted by name, is what the shop must show.
    first_page = toolshop.api.products.list_page(STARTING_FILTER, 1, sort=ProductSort.NAME_UP)
    expected = Verify.response(first_page).has_status(200).fits(ListedPage)
    Verify.value(expected.last_page, Check.ENOUGH_PAGES).differs_from(1)

    toolshop.ui.home.open()
    pagination = toolshop.ui.home.pagination
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        pagination.open(expected.last_page)
    last = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)
    Verify.value(last.names, Check.PRODUCT_NAMES).differs_from(expected.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts([str(expected.last_page)])

    toolshop.ui.home.filters.sort_by(ProductSort.NAME_UP)

    Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES).has_texts(expected.names)
    # Known bug: the products are right, but the page buttons still show the last page.
    with KnownDefect(Defect.HOME_SORTED_PAGE_BUTTONS):
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])
        Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0207")
def test_filtering_returns_to_the_first_page(toolshop: ToolshopManager) -> None:
    """Choosing a brand on a later page shows the first page of that brand.

    Flow: open page 3, tick the largest brand, then check the products and the page number.
    """
    # The largest brand, so that its list still has several pages.
    listed = toolshop.catalog.read(STARTING_FILTER, sort=ProductSort.NAME_UP)
    brand = toolshop.catalog.largest_brand(listed)

    toolshop.ui.home.open()
    pagination = toolshop.ui.home.pagination
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        pagination.open(3)
    third = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["3"])

    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.filters.tick_brand(brand.id)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)

    Verify.items([product.brand.id for product in listing.data]).all_equal(brand.id, Check.OF_BRAND)
    Verify.value(listing.total, Check.TOTAL).differs_from(third.total)
    # Read from the answer, because a later page also holds only products of this brand.
    Verify.value(listing.current_page, Check.CURRENT_PAGE).equals(1)
    # A list that fits on one page would have no page buttons to check.
    Verify.value(listing.last_page, Check.ENOUGH_PAGES).differs_from(1)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0208")
def test_page_buttons_stop_at_both_ends(toolshop: ToolshopManager) -> None:
    """Previous and next are disabled only at the ends, and a single page has no buttons.

    Flow: walk through mocked pages from first to last, then show a list of one page.
    """
    first, second, last = MOCKED_PAGES
    names = Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES)
    pagination = toolshop.ui.home.pagination

    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, first.as_json())
    toolshop.ui.home.open()
    names.has_texts(first.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])
    Verify.element(pagination.previous, Check.PREVIOUS).is_visible()
    Verify.element(pagination.next, Check.NEXT).is_visible()
    Verify.element(pagination.disabled_previous, Check.PREVIOUS_DISABLED).has_count(1)
    Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)

    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, second.as_json())
    pagination.next.click()
    names.has_texts(second.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["2"])
    Verify.element(pagination.previous, Check.PREVIOUS).is_visible()
    Verify.element(pagination.next, Check.NEXT).is_visible()
    Verify.element(pagination.disabled_previous, Check.PREVIOUS_DISABLED).has_count(0)
    Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)

    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, last.as_json())
    pagination.next.click()
    names.has_texts(last.names)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["3"])
    Verify.element(pagination.previous, Check.PREVIOUS).is_visible()
    Verify.element(pagination.next, Check.NEXT).is_visible()
    Verify.element(pagination.disabled_previous, Check.PREVIOUS_DISABLED).has_count(0)
    Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(1)

    # A list that fits on one page.
    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_SEARCH.as_json())
    toolshop.ui.home.open()
    names.has_texts(MOCKED_SEARCH.names)
    Verify.element(pagination.buttons, Check.PAGE_BUTTONS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0209")
def test_category_filter_shows_the_category_tree(toolshop: ToolshopManager) -> None:
    """The filter shows every main category and subcategory from the API, in the same order."""
    with toolshop.network.expect_response(UrlPattern.CATEGORY_TREE) as answer:
        toolshop.ui.home.open()

    tree = Verify.response(answer.value).has_status(200).fits_each(MainCategory)
    Verify.value(tree, Check.MAIN_CATEGORIES).differs_from([])
    Verify.element(toolshop.ui.home.filters.main_categories, Check.MAIN_CATEGORIES).has_texts(
        [category.name for category in tree]
    )
    for index, category in enumerate(tree):
        Verify.element(
            toolshop.ui.home.filters.subcategories(index), Check.SUBCATEGORIES
        ).has_texts(category.subcategory_names)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0210")
def test_late_first_list_does_not_replace_search_results(toolshop: ToolshopManager) -> None:
    """A slow first list does not replace the search results that are already shown.

    Flow: hold back the first list, search, let the first list arrive, check the results again.
    """
    toolshop.network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    first_list = toolshop.network.hold_first(UrlPattern.PRODUCT_LIST)
    toolshop.ui.home.open_without_list()
    toolshop.ui.home.search(SEARCH_TEXT)
    names = Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES)
    names.has_texts(MOCKED_SEARCH.names)

    first_list.answer(MOCKED_LATE_LIST.as_json())

    Verify.element(toolshop.ui.home.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    # Known bug: the late list replaces the results.
    with KnownDefect(Defect.HOME_LATE_FIRST_LIST):
        names.has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0211")
def test_late_answer_to_an_old_filter_is_ignored(toolshop: ToolshopManager) -> None:
    """A slow answer to an old filter does not replace the list of the newest one.

    Flow: hold back the answer to the first filter, choose a second, then let the first arrive.
    """
    toolshop.ui.home.open()
    toolshop.network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_SEARCH.as_json())
    first_filter = toolshop.network.hold_first(UrlPattern.PRODUCT_LIST)
    toolshop.ui.home.filters.brands.nth(0).click()
    toolshop.ui.home.filters.brands.nth(1).click()
    names = Verify.element(toolshop.ui.home.product_names, Check.PRODUCT_NAMES)
    names.has_texts(MOCKED_SEARCH.names)

    first_filter.answer(MOCKED_LATE_LIST.as_json())

    # Known bug: the late answer replaces the newer list.
    with KnownDefect(Defect.HOME_LATE_FILTER):
        names.has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0212")
def test_price_slider_limits_the_list(toolshop: ToolshopManager) -> None:
    """Both ends of the price slider limit the products that are listed.

    Flow: raise the lowest price, lower the highest, then compare the prices with the handles.
    """
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.open()
    full = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)

    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.lowest_price.press(Key.PAGE_UP)
    raised = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)

    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.home.highest_price.press(Key.PAGE_DOWN)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.home.product_names)

    # Read the limits from the handles, and check that both really moved.
    (lowest,) = toolshop.ui.home.lowest_price.attributes(SLIDER_VALUE)
    (highest,) = toolshop.ui.home.highest_price.attributes(SLIDER_VALUE)
    chosen = PriceRange(lowest=Decimal(lowest), highest=Decimal(highest))
    Verify.value(chosen.lowest > STARTING_PRICES.lowest, Check.MOVED_INWARDS).equals(expected=True)
    Verify.value(chosen.highest < STARTING_PRICES.highest, Check.MOVED_INWARDS).equals(
        expected=True
    )

    prices = [Money.read(text) for text in toolshop.ui.home.prices.texts]
    Verify.value(prices, Check.PRODUCT_PRICES).differs_from([])
    outside = [price for price in prices if not chosen.includes(price)]
    Verify.value(outside, Check.IN_HANDLES).equals([])
    # The first page holds the cheapest products, so only the totals show the upper limit.
    Verify.value(raised.total, Check.TOTAL).differs_from(full.total)
    Verify.value(listing.total, Check.TOTAL).differs_from(raised.total)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0213")
def test_next_page_opens_with_the_keyboard(
    toolshop: ToolshopManager, on_private_copy: bool
) -> None:
    """The next page can be opened without a mouse.

    Flow: check that there is a next page, put the focus on its button, press Enter.
    """
    toolshop.ui.home.open()
    pagination = toolshop.ui.home.pagination
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])
    Verify.element(pagination.next, Check.NEXT).is_visible()
    Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)

    pagination.next.focus()

    # The live shop is newer, and its page buttons are real buttons.
    with KnownDefect(Defect.HOME_PAGES_BY_KEYBOARD, exists=on_private_copy):
        Verify.element(pagination.next, Check.NEXT).is_focused()
        toolshop.ui.home.page.press(Key.ENTER)
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["2"])
