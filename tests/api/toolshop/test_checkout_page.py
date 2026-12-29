"""API tests of the rules behind the Toolshop checkout page."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.payment_page import CASH_ON_DELIVERY, PAYMENT_CASES
from resources.types.toolshop.invoices_page import Guest, Order
from resources.types.toolshop.payment_page import PaymentCase
from resources.types.toolshop.users_page import Address
from src.backend.types.refusal import FieldErrors
from src.backend.types.toolshop.invoices_page import Invoice
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout")
@pytest.mark.testcase("TC-0121")
@pytest.mark.parametrize("case", PAYMENT_CASES, ids=[case.name for case in PAYMENT_CASES])
def test_payment_check_accepts_only_valid_details(
    toolshop: ToolshopManager, case: PaymentCase
) -> None:
    """The payment check accepts valid details, and names exactly the fields that are wrong."""
    response = toolshop.api.payment.check(case.payment)

    answer = Verify.response(response).has_status(case.status).fits(FieldErrors)
    Verify.value(set(answer.errors), Check.WRONG_FIELDS).equals(case.wrong_fields)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0125")
def test_one_cart_makes_one_order(
    toolshop: ToolshopManager, billing_address: Address, guest: Guest
) -> None:
    """Ordering the same cart twice does not make a second order.

    Flow: place an order, send it again, then compare the invoice numbers.
    """
    cart = toolshop.carts.fill(ORDINARY_ONLY)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)
    placed = toolshop.api.invoices.place_guest_order(order, guest)
    first = Verify.response(placed).is_successful().fits(Invoice)

    again = toolshop.api.invoices.place_guest_order(order, guest)

    # A crash is neither a refusal nor proof that the defect is gone.
    Verify.response(again).has_no_server_error()
    # The shop may refuse the second order, or answer with the first invoice.
    is_accepted = again.status in range(200, 300)
    number = Verify.response(again).fits(Invoice).invoice_number if is_accepted else None
    # Known bug: the second order gets an invoice of its own.
    with KnownDefect(Defect.CHECKOUT_REPEATED_ORDER):
        Verify.items({None, first.invoice_number}).includes(number)
