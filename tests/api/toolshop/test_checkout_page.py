"""API tests of the rules behind the Toolshop checkout page."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.payment_page import CASH_ON_DELIVERY, PAYMENT_CASES
from resources.types.toolshop.invoices_page import Guest, Order
from resources.types.toolshop.payment_page import PaymentCase
from resources.types.toolshop.users_page import Address
from src.backend.pages.toolshop.invoices_page import InvoicesPage
from src.backend.pages.toolshop.payment_page import PaymentPage
from src.backend.types.refusal import FieldErrors
from src.backend.types.toolshop.invoices_page import Invoice
from tests.fixtures.cart_builder import CartBuilder
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout")
@pytest.mark.testcase("TC-0121")
@pytest.mark.requirement("CHECKOUT-11", "CHECKOUT-12", "CHECKOUT-13", "CHECKOUT-14", "CHECKOUT-15")
@pytest.mark.parametrize("case", PAYMENT_CASES, ids=[case.name for case in PAYMENT_CASES])
def test_payment_check_accepts_only_valid_details(
    payment_page: PaymentPage, case: PaymentCase
) -> None:
    response = payment_page.check(case.payment)

    answer = Verify.response(response).has_status(case.status).fits(FieldErrors)
    Verify.value(set(answer.errors), Check.WRONG_FIELDS).equals(case.wrong_fields)


@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0125")
@pytest.mark.requirement("CHECKOUT-17")
def test_one_cart_makes_one_order(
    cart_builder: CartBuilder,
    invoices_api_page: InvoicesPage,
    billing_address: Address,
    guest: Guest,
) -> None:
    cart = cart_builder.fill(ORDINARY_ONLY)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)
    placed = invoices_api_page.place_guest_order(order, guest)
    first = Verify.response(placed).is_successful().fits(Invoice)

    again = invoices_api_page.place_guest_order(order, guest)

    # A crash is neither a refusal nor proof that the defect is gone.
    Verify.response(again).has_no_server_error()
    is_accepted = again.status in range(200, 300)
    number = Verify.response(again).fits(Invoice).invoice_number if is_accepted else None
    with KnownDefect(Defect.CHECKOUT_REPEATED_ORDER):
        Verify.items({None, first.invoice_number}).includes(number)
