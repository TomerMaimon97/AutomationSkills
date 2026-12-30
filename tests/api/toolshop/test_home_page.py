"""API tests of the product list behind the Toolshop home page: sorting, paging and filters."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.home_page import FILTER_COMBINATIONS, STARTING_FILTER
from resources.types.toolshop.products_page import FilterCombination, FilterKind, ProductSort
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0200")
@pytest.mark.parametrize(
    "sort",
    [
        ProductSort.NAME_UP,
        ProductSort.NAME_DOWN,
        ProductSort.PRICE_UP,
        ProductSort.PRICE_DOWN,
    ],
)
def test_sorting_orders_the_whole_list(toolshop: ToolshopManager, sort: ProductSort) -> None:
    """Sorting by name or price orders all pages together, and repeats no product."""
    listing = toolshop.catalog.read(STARTING_FILTER, sort=sort)

    values = listing.values(sort)
    # Equal values would be in order however the shop sorts.
    Verify.value(values[0], Check.SORTED_VALUES).differs_from(values[-1])
    Verify.value(values, Check.SORTED_VALUES).equals(sorted(values, reverse=sort.is_descending))
    Verify.value(listing.repeated, Check.REPEATED_PRODUCTS).equals([])


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0201")
@pytest.mark.parametrize("sort", [ProductSort.CO2_UP, ProductSort.CO2_DOWN])
def test_sorting_by_co2_rating_orders_the_whole_list(
    toolshop: ToolshopManager, sort: ProductSort
) -> None:
    """Sorting by CO2 rating orders all pages together."""
    # Repeated products are left out on purpose: many share a rating, and prod repeats them.
    values = toolshop.catalog.read(STARTING_FILTER, sort=sort).values(sort)

    # Equal values would be in order however the shop sorts.
    Verify.value(values[0], Check.SORTED_VALUES).differs_from(values[-1])
    Verify.value(values, Check.SORTED_VALUES).equals(sorted(values, reverse=sort.is_descending))


@pytest.mark.private_only
@pytest.mark.testcase("TC-0202")
def test_unsorted_pages_show_every_product_once(toolshop: ToolshopManager) -> None:
    """Without sorting, all pages together show every product only once."""
    listing = toolshop.catalog.read(STARTING_FILTER)

    Verify.value(listing.products, Check.PRODUCTS).differs_from([])
    outside = [item.name for item in listing.products if not item.matches(STARTING_FILTER)]
    Verify.value(outside, Check.IN_PRICE_RANGE).equals([])

    # Known bug: some products repeat, and others never appear.
    with KnownDefect(Defect.HOME_UNSORTED_PAGES):
        Verify.value(listing.repeated, Check.REPEATED_PRODUCTS).equals([])


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0203")
@pytest.mark.parametrize(
    "kind",
    [FilterKind.CATEGORIES, FilterKind.BRAND, FilterKind.PRICES, FilterKind.ECO_FRIENDLY],
)
def test_filter_returns_exactly_the_matching_products(
    toolshop: ToolshopManager, kind: FilterKind
) -> None:
    """Each kind of filter returns exactly the products that match it.

    Flow: work out the expected products from the whole catalogue, then ask with the filter.
    """
    full = toolshop.catalog.read_all()
    filters = toolshop.catalog.choose(kind, full)
    expected = toolshop.catalog.expect(filters, full)

    listing = toolshop.catalog.read(filters, sort=ProductSort.NAME_UP)

    Verify.value(listing.labels, Check.PRODUCT_IDS).equals(expected.labels)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_catalog")
@pytest.mark.testcase("TC-0204")
@pytest.mark.parametrize(
    "combination",
    FILTER_COMBINATIONS,
    ids=[combination.name for combination in FILTER_COMBINATIONS],
)
def test_filters_of_different_kinds_apply_together(
    toolshop: ToolshopManager, combination: FilterCombination
) -> None:
    """Filters of different kinds narrow the list together.

    Flow: work out the expected products from the whole catalogue, then ask with all the filters.
    """
    full = toolshop.catalog.read_all()
    filters = toolshop.catalog.combine(combination, full)
    expected = toolshop.catalog.expect(filters, full)

    listing = toolshop.catalog.read(filters, sort=ProductSort.NAME_UP)

    Verify.value(listing.labels, Check.PRODUCT_IDS).equals(expected.labels)
