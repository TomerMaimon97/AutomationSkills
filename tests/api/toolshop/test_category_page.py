"""API tests of the product list behind the Toolshop category pages."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.category_page import HAND_TOOLS
from resources.types.toolshop.products_page import FilterKind, ProductSort
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.categories_page import MainCategory
from tests.fixtures.product_catalog import ProductCatalog
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def hand_tools(toolshop_api: ToolshopApi) -> frozenset[str | int]:
    """Return the IDs of the subcategories of Hand Tools."""
    tree = (
        Verify.response(toolshop_api.categories.list_tree()).has_status(200).fits_each(MainCategory)
    )
    (main,) = (category for category in tree if category.slug == HAND_TOOLS)
    return frozenset(category.id for category in main.sub_categories)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "categories", "brands")
@pytest.mark.testcase("TC-0214")
@pytest.mark.requirement("CATEGORY-01", "CATEGORY-04", "CATEGORY-05")
@pytest.mark.parametrize(
    "kind",
    [FilterKind.NONE, FilterKind.CATEGORIES, FilterKind.BRAND, FilterKind.ECO_FRIENDLY],
)
def test_category_returns_exactly_its_products(
    product_catalog: ProductCatalog, hand_tools: frozenset[str | int], kind: FilterKind
) -> None:
    full = product_catalog.read_all()
    in_category = full.in_categories(hand_tools)
    filters = product_catalog.choose(kind, in_category)
    expected = product_catalog.expect(filters, in_category)
    Verify.value(in_category.total, Check.TOTAL).differs_from(full.total)

    listing = product_catalog.read(filters, sort=ProductSort.NAME_UP, main_category=HAND_TOOLS)

    Verify.value(listing.labels, Check.PRODUCT_IDS).equals(expected.labels)


@pytest.mark.private_only
@pytest.mark.requires_feature("products", "categories")
@pytest.mark.testcase("TC-0215")
@pytest.mark.requirement("CATEGORY-07")
def test_unsorted_pages_of_a_category_show_every_product_once(
    product_catalog: ProductCatalog, hand_tools: frozenset[str | int]
) -> None:
    listing = product_catalog.read(main_category=HAND_TOOLS)

    Verify.items(listing.products).all_match(
        lambda product: product.category.id in hand_tools, Check.IN_CATEGORY
    )
    with KnownDefect(Defect.CATEGORY_UNSORTED_PAGES):
        Verify.value(listing.repeated, Check.REPEATED_PRODUCTS).equals([])
