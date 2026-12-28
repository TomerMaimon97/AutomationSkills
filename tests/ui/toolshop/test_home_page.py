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
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.categories_page import MainCategory
from src.backend.types.toolshop.products_page import ListedPage
from src.components.money import Money
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from tests.fixtures.product_catalog import ProductCatalog
from tests.fixtures.shown_list import ShownList
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0002")
def test_search_shows_only_matching_products(
    network: BrowserNetwork, toolshop: ToolshopPages, environment: Environment
) -> None:
    toolshop.home.open()
    with network.capture(environment.api_url or "") as traffic:
        toolshop.home.search(SEARCH_TEXT)
        Verify.element(toolshop.home.search_results, Check.SEARCH_RESULTS).is_visible()

    # Shops differ in the method they search with, so only the number and the answers count.
    answers = [exchange.status for exchange in traffic if exchange.path == ApiPath.PRODUCT_SEARCH]
    Verify.value(answers, Check.SEARCH_ANSWERS).equals([200])
    Verify.element(toolshop.home.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    known_product = toolshop.home.product_names.filter(has_text=KNOWN_PRODUCT)
    Verify.element(known_product, Check.KNOWN_PRODUCT).is_visible()
    other_products = toolshop.home.product_names.filter(has_not_text=MATCHING_NAME)
    Verify.element(other_products, Check.OTHER_PRODUCTS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0008")
def test_shop_says_when_nothing_matches(network: BrowserNetwork, toolshop: ToolshopPages) -> None:
    toolshop.home.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as answer:
        toolshop.home.search(UNKNOWN_TEXT)

    # The shop shows the same message after a failure, so rule that out first.
    Verify.response(answer.value).has_status(200)
    Verify.element(toolshop.home.no_results, Check.NO_RESULTS).contains_text(NO_RESULTS)
    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_count(0)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0012")
def test_markup_in_the_search_text_is_shown_as_text(toolshop: ToolshopPages) -> None:
    toolshop.home.open()
    toolshop.home.search(MARKUP)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.home.search_caption, Check.SEARCH_CAPTION).contains_text(MARKUP)


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0003")
def test_shop_lists_what_the_search_api_returns(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())

    toolshop.home.open()
    toolshop.home.search(SEARCH_TEXT)

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0009")
def test_search_works_again_after_a_server_error(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, SERVER_ERROR, status=500)
    toolshop.home.open()
    with network.expect_response(UrlPattern.PRODUCT_SEARCH) as failed:
        toolshop.home.search(SEARCH_TEXT)
    Verify.response(failed.value).has_status(500)

    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    toolshop.home.search(SEARCH_TEXT)

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0010")
def test_markup_in_a_product_name_is_shown_as_text(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_MARKUP.as_json())

    toolshop.home.open()
    toolshop.home.search(SEARCH_TEXT)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_MARKUP.names)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0205")
def test_main_category_ticks_all_of_its_subcategories(
    toolshop: ToolshopPages, shown_list: ShownList, hand_tools_category: MainCategory
) -> None:
    full = shown_list.after(toolshop.home.open, toolshop.home.product_names)
    subcategories = {category.id for category in hand_tools_category.sub_categories}

    listing = shown_list.after(
        lambda: toolshop.home.filters.tick_category(hand_tools_category.id),
        toolshop.home.product_names,
    )

    ticked = toolshop.home.filters.ticked_categories
    Verify.element(ticked, Check.TICKED_CATEGORIES).has_count(len(subcategories) + 1)
    Verify.value(set(ticked.values), Check.TICKED_CATEGORIES).equals(
        {str(category_id) for category_id in (hand_tools_category.id, *subcategories)}
    )
    Verify.items(listing.data).all_match(
        lambda product: product.category.id in subcategories, Check.IN_CATEGORY
    )
    Verify.value(listing.total, Check.TOTAL).differs_from(full.total)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0206")
def test_sorting_returns_to_the_first_page(
    toolshop: ToolshopPages, shown_list: ShownList, toolshop_api: ToolshopApi
) -> None:
    answer = toolshop_api.products.list_page(STARTING_FILTER, 1, sort=ProductSort.NAME_UP)
    expected = Verify.response(answer).has_status(200).fits(ListedPage)
    Verify.value(expected.last_page, Check.ENOUGH_PAGES).differs_from(1)
    toolshop.home.open()
    last = shown_list.after(
        lambda: toolshop.home.pagination.open(expected.last_page), toolshop.home.product_names
    )
    Verify.value(last.names, Check.PRODUCT_NAMES).differs_from(expected.names)
    pagination = toolshop.home.pagination
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts([str(expected.last_page)])

    toolshop.home.filters.sort_by(ProductSort.NAME_UP)

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(expected.names)
    with KnownDefect(Defect.HOME_SORTED_PAGE_BUTTONS):
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])
        Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0207")
def test_filtering_returns_to_the_first_page(
    toolshop: ToolshopPages, shown_list: ShownList, product_catalog: ProductCatalog
) -> None:
    listed = product_catalog.read(STARTING_FILTER, sort=ProductSort.NAME_UP)
    brand = product_catalog.largest_brand(listed)
    toolshop.home.open()
    third = shown_list.after(lambda: toolshop.home.pagination.open(3), toolshop.home.product_names)
    pagination = toolshop.home.pagination
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["3"])

    listing = shown_list.after(
        lambda: toolshop.home.filters.tick_brand(brand.id), toolshop.home.product_names
    )

    Verify.items(listing.data).all_match(
        lambda product: product.brand.id == brand.id, Check.OF_BRAND
    )
    Verify.value(listing.total, Check.TOTAL).differs_from(third.total)
    # Read from the answer, because a later page also holds only products of this brand.
    Verify.value(listing.current_page, Check.CURRENT_PAGE).equals(1)
    # A list that fits on one page would have no page buttons to check.
    Verify.value(listing.last_page, Check.ENOUGH_PAGES).differs_from(1)
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0208")
def test_page_buttons_stop_at_both_ends(network: BrowserNetwork, toolshop: ToolshopPages) -> None:
    pagination = toolshop.home.pagination
    first, *_, last = MOCKED_PAGES

    for mocked in MOCKED_PAGES:
        network.mock_json(UrlPattern.PRODUCT_LIST, mocked.as_json())
        if mocked is first:
            toolshop.home.open()
        else:
            pagination.next.click()

        Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(mocked.names)
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts([str(mocked.page)])
        Verify.element(pagination.previous, Check.PREVIOUS).is_visible()
        Verify.element(pagination.next, Check.NEXT).is_visible()
        Verify.element(pagination.disabled_previous, Check.PREVIOUS_DISABLED).has_count(
            1 if mocked is first else 0
        )
        Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(
            1 if mocked is last else 0
        )

    network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_SEARCH.as_json())
    toolshop.home.open()

    Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES).has_texts(MOCKED_SEARCH.names)
    Verify.element(pagination.buttons, Check.PAGE_BUTTONS).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0209")
def test_category_filter_shows_the_category_tree(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    with network.expect_response(UrlPattern.CATEGORY_TREE) as answer:
        toolshop.home.open()

    tree = Verify.response(answer.value).has_status(200).fits_each(MainCategory)
    Verify.value(tree, Check.MAIN_CATEGORIES).differs_from([])
    Verify.element(toolshop.home.filters.main_categories, Check.MAIN_CATEGORIES).has_texts(
        [category.name for category in tree]
    )
    for index, category in enumerate(tree):
        Verify.element(toolshop.home.filters.subcategories(index), Check.SUBCATEGORIES).has_texts(
            category.subcategory_names
        )


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0210")
def test_late_first_list_does_not_replace_search_results(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
) -> None:
    network.mock_json(UrlPattern.PRODUCT_SEARCH, MOCKED_SEARCH.as_json())
    first_list = network.hold_first(UrlPattern.PRODUCT_LIST)
    toolshop.home.open_without_list()
    toolshop.home.search(SEARCH_TEXT)
    names = Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES)
    names.has_texts(MOCKED_SEARCH.names)

    first_list.answer(MOCKED_LATE_LIST.as_json())

    Verify.element(toolshop.home.search_caption, Check.SEARCH_CAPTION).contains_text(SEARCH_TEXT)
    with KnownDefect(Defect.HOME_LATE_FIRST_LIST):
        names.has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0211")
def test_late_answer_to_an_old_filter_is_ignored(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
) -> None:
    toolshop.home.open()
    network.mock_json(UrlPattern.PRODUCT_LIST, MOCKED_SEARCH.as_json())
    first_filter = network.hold_first(UrlPattern.PRODUCT_LIST)
    toolshop.home.filters.brands.nth(0).click()
    toolshop.home.filters.brands.nth(1).click()
    names = Verify.element(toolshop.home.product_names, Check.PRODUCT_NAMES)
    names.has_texts(MOCKED_SEARCH.names)

    first_filter.answer(MOCKED_LATE_LIST.as_json())

    with KnownDefect(Defect.HOME_LATE_FILTER):
        names.has_texts(MOCKED_SEARCH.names)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0212")
def test_price_slider_limits_the_list(toolshop: ToolshopPages, shown_list: ShownList) -> None:
    full = shown_list.after(toolshop.home.open, toolshop.home.product_names)

    raised = shown_list.after(
        lambda: toolshop.home.lowest_price.press(Key.PAGE_UP), toolshop.home.product_names
    )
    listing = shown_list.after(
        lambda: toolshop.home.highest_price.press(Key.PAGE_DOWN), toolshop.home.product_names
    )

    (lowest,) = toolshop.home.lowest_price.attributes(SLIDER_VALUE)
    (highest,) = toolshop.home.highest_price.attributes(SLIDER_VALUE)
    chosen = PriceRange(lowest=Decimal(lowest), highest=Decimal(highest))
    Verify.value(chosen.lowest > STARTING_PRICES.lowest, Check.MOVED_INWARDS).equals(expected=True)
    Verify.value(chosen.highest < STARTING_PRICES.highest, Check.MOVED_INWARDS).equals(
        expected=True
    )
    prices = [Money.read(text) for text in toolshop.home.prices.texts]
    Verify.items(prices).all_match(chosen.includes, Check.IN_HANDLES)
    # The first page holds the cheapest products, so only the totals show the upper limit.
    Verify.value(raised.total, Check.TOTAL).differs_from(full.total)
    Verify.value(listing.total, Check.TOTAL).differs_from(raised.total)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0213")
def test_next_page_opens_with_the_keyboard(toolshop: ToolshopPages, on_private_copy: bool) -> None:
    toolshop.home.open()
    pagination = toolshop.home.pagination
    Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["1"])
    Verify.element(pagination.next, Check.NEXT).is_visible()
    Verify.element(pagination.disabled_next, Check.NEXT_DISABLED).has_count(0)

    pagination.next.focus()

    # The live shop is newer, and its page buttons are real buttons.
    with KnownDefect(Defect.HOME_PAGES_BY_KEYBOARD, exists=on_private_copy):
        Verify.element(pagination.next, Check.NEXT).is_focused()
        toolshop.home.page.press(Key.ENTER)
        Verify.element(pagination.current, Check.CURRENT_PAGE).has_texts(["2"])
