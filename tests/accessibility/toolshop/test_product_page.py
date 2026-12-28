"""Accessibility tests of the Toolshop page of one product."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.product_page import KNOWN_VIOLATIONS
from src.backend.types.toolshop.products_page import RelatedProduct
from src.pages.toolshop_pages import ToolshopPages
from tests.fixtures.product_catalog import ProductCatalog
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("product_specs", "current_frontend")
@pytest.mark.testcase("TC-0234")
def test_product_page_has_no_new_severe_accessibility_problems(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
    product_catalog: ProductCatalog,
    axe_scanner: AxeScanner,
) -> None:
    product, _ = product_catalog.with_others(product_catalog.read_all())
    related = UrlPattern.RELATED_PRODUCTS.format(product_id=product.id)
    with network.expect_response(related) as answer:
        toolshop.product.open_product(product.id)
    others = Verify.response(answer.value).has_status(200).fits_each(RelatedProduct)
    # Both load after the page does, and a scan without them would miss their problems.
    Verify.element(toolshop.product.specifications.first, Check.SPECIFICATIONS).is_visible()
    Verify.value(others, Check.RELATED_NAMES).differs_from([])
    Verify.element(toolshop.product.related_names, Check.RELATED_NAMES).has_count(len(others))

    new = [item for item in axe_scanner.severe_violations() if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
