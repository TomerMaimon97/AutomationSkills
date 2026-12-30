"""A penetration test against the Toolshop cart: prices must come from the server."""

import pytest

from resources.messages import Check
from resources.test_data.toolshop.cart_page import TAMPERED_PRICE_FIELDS
from resources.types.toolshop.products_page import ProductKind
from src.backend.types.toolshop.cart_page import Cart
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0582")
def test_a_client_sent_price_is_ignored(toolshop: ToolshopManager) -> None:
    """The cart keeps the catalogue price when a tiny price and discount are sent with a product.

    Flow: add a product while sending a tiny price, then read the cart's line back.
    """
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart_id = toolshop.carts.empty()

    tampered = toolshop.api.cart.add_with_fields(cart_id, product.id, TAMPERED_PRICE_FIELDS)
    Verify.response(tampered).has_no_server_error()

    cart = Verify.response(toolshop.api.cart.read(cart_id)).has_status(200).fits(Cart)
    (line,) = cart.cart_items
    Verify.value(line.product.price, Check.TAMPERED_PRICE).equals(product.price)
