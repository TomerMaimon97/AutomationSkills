"""API tests of what the Toolshop page of one product shows."""

import pytest

from resources.messages import Check
from src.backend.types.toolshop.products_page import RelatedProduct
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0232")
def test_related_products_are_the_others_of_the_same_category(toolshop: ToolshopManager) -> None:
    """The related products are all others of the same category, without the product itself."""
    product, others = toolshop.catalog.with_others(toolshop.catalog.read_all())

    response = toolshop.api.products.list_related(product.id)

    related = Verify.response(response).has_status(200).fits_each(RelatedProduct)
    Verify.items([item.category.id for item in related]).all_equal(
        product.category.id, Check.IN_CATEGORY
    )

    related_ids = {item.id for item in related}
    Verify.items(related_ids).excludes(product.id)

    # Rentals of the category may be suggested too, so only the missing products count.
    missing = [other.name for other in others if other.id not in related_ids]
    Verify.value(missing, Check.MISSING_RELATED).equals([])
