"""Accessibility tests of the Toolshop page of one product."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.product_page import KNOWN_VIOLATIONS
from src.backend.types.toolshop.products_page import RelatedProduct
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("product_specs", "current_frontend")
@pytest.mark.testcase("TC-0234")
def test_product_page_has_no_new_severe_accessibility_problems(
    toolshop: ToolshopManager, axe_scanner: AxeScanner
) -> None:
    """The product page has no severe accessibility problem that is not already known.

    Flow: open a product with specifications and related products, wait for both, then scan.
    """
    product, _ = toolshop.catalog.with_others(toolshop.catalog.read_all())
    related = UrlPattern.RELATED_PRODUCTS.format(product_id=product.id)
    with toolshop.network.expect_response(related) as answer:
        toolshop.ui.product.open_product(product.id)
    others = Verify.response(answer.value).has_status(200).fits_each(RelatedProduct)

    # Both load after the page does, and a scan without them would miss their problems.
    Verify.element(toolshop.ui.product.specifications.first, Check.SPECIFICATIONS).is_visible()
    Verify.value(others, Check.RELATED_NAMES).differs_from([])
    Verify.element(toolshop.ui.product.related_names, Check.RELATED_NAMES).has_count(len(others))

    new = [item for item in axe_scanner.severe_violations() if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
