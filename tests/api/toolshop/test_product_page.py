"""API tests of what the Toolshop page of one product shows."""

import pytest

from resources.messages import Check
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.types.toolshop.products_page import RelatedProduct
from tests.fixtures.product_catalog import ProductCatalog
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("products")
@pytest.mark.testcase("TC-0232")
@pytest.mark.requirement("PRODUCT-14")
def test_related_products_are_the_others_of_the_same_category(
    products_page: ProductsPage, product_catalog: ProductCatalog
) -> None:
    product, others = product_catalog.with_others(product_catalog.read_all())

    response = products_page.list_related(product.id)

    related = Verify.response(response).has_status(200).fits_each(RelatedProduct)
    Verify.items(related).all_match(
        lambda item: item.category.id == product.category.id, Check.IN_CATEGORY
    )
    related_ids = {item.id for item in related}
    Verify.items(related_ids).excludes(product.id)
    # Rentals of the category may be suggested too, so only the missing products count.
    missing = [other.name for other in others if other.id not in related_ids]
    Verify.value(missing, Check.MISSING_RELATED).equals([])
