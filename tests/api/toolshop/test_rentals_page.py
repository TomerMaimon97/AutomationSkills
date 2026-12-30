"""API tests of the product list behind the Toolshop rentals page."""

import pytest

from resources.messages import Check
from resources.types.toolshop.products_page import ProductFilter
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0235")
def test_rental_filter_separates_rentals_from_products_for_sale(toolshop: ToolshopManager) -> None:
    """The rental filter returns only rentals, and the list without it returns none."""
    rentals = toolshop.catalog.read(ProductFilter(rentals=True))
    Verify.value(rentals.products, Check.PRODUCTS).differs_from([])
    not_rented = [product.name for product in rentals.products if not product.is_rental]
    Verify.value(not_rented, Check.IS_RENTAL).equals([])

    full = toolshop.catalog.read_all()
    Verify.value(full.products, Check.PRODUCTS).differs_from([])
    rented = [product.name for product in full.products if product.is_rental]
    Verify.value(rented, Check.IS_FOR_SALE).equals([])
