"""API tests of the product list behind the Toolshop category pages."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.category_page import HAND_TOOLS
from resources.types.toolshop.products_page import FilterKind, ProductSort
from src.backend.types.toolshop.categories_page import MainCategory
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def hand_tools(toolshop: ToolshopManager) -> frozenset[str | int]:
    """Return the IDs of the subcategories of Hand Tools."""
    tree = (
        Verify.response(toolshop.api.categories.list_tree()).has_status(200).fits_each(MainCategory)
    )
    (main,) = (category for category in tree if category.slug == HAND_TOOLS)
    return frozenset(category.id for category in main.sub_categories)


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0214")
@pytest.mark.parametrize(
    "kind",
    [FilterKind.NONE, FilterKind.CATEGORIES, FilterKind.BRAND, FilterKind.ECO_FRIENDLY],
)
def test_category_returns_exactly_its_products(
    toolshop: ToolshopManager, hand_tools: frozenset[str | int], kind: FilterKind
) -> None:
    """A category returns exactly its own products, with and without a further filter.

    Flow: work out the expected products from the whole catalogue, then ask for the category.
    """
    full = toolshop.catalog.read_all()
    in_category = full.in_categories(hand_tools)
    filters = toolshop.catalog.choose(kind, in_category)
    expected = toolshop.catalog.expect(filters, in_category)
    # The category must be smaller than the shop, or it would prove nothing.
    Verify.value(in_category.total, Check.TOTAL).differs_from(full.total)

    listing = toolshop.catalog.read(filters, sort=ProductSort.NAME_UP, main_category=HAND_TOOLS)

    Verify.value(listing.labels, Check.PRODUCT_IDS).equals(expected.labels)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0215")
def test_unsorted_pages_of_a_category_show_every_product_once(
    toolshop: ToolshopManager, hand_tools: frozenset[str | int]
) -> None:
    """Without sorting, all pages of a category together show every product only once."""
    listing = toolshop.catalog.read(main_category=HAND_TOOLS)

    Verify.items(listing.products).all_match(
        lambda product: product.category.id in hand_tools, Check.IN_CATEGORY
    )
    # Known bug: some products repeat, and others never appear.
    with KnownDefect(Defect.CATEGORY_UNSORTED_PAGES):
        Verify.value(listing.repeated, Check.REPEATED_PRODUCTS).equals([])
