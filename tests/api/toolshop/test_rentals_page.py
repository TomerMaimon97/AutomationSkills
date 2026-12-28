"""API tests of the product list behind the Toolshop rentals page."""

import pytest

from resources.messages import Check
from resources.types.toolshop.products_page import ProductFilter
from tests.fixtures.product_catalog import ProductCatalog
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0235")
@pytest.mark.requirement("RENTALS-01")
def test_rental_filter_separates_rentals_from_products_for_sale(
    product_catalog: ProductCatalog,
) -> None:
    rentals = product_catalog.read(ProductFilter(rentals=True))
    Verify.items(rentals.products).all_match(lambda product: product.is_rental, Check.IS_RENTAL)

    full = product_catalog.read_all()
    Verify.items(full.products).all_match(lambda product: not product.is_rental, Check.IS_FOR_SALE)
