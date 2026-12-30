"""Accessibility tests of the Toolshop checkout page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.checkout_page import KNOWN_VIOLATIONS, MOCKED_ADDRESS
from resources.test_data.toolshop.payment_page import CREDIT_CARD
from resources.types.toolshop.invoices_page import Guest
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0129")
def test_checkout_has_no_new_severe_accessibility_problems(
    toolshop: ToolshopManager, axe_scanner: AxeScanner, guest: Guest
) -> None:
    """No step of the checkout has a severe accessibility problem that is not already known.

    Flow: go through the checkout as a guest, scan each step, compare with the known problems.
    """
    checkout = toolshop.checkout
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())

    checkout.open_with(toolshop.carts.fill(ORDINARY_ONLY).id)
    Verify.element(checkout.header.cart_badge, Check.CART_BADGE).is_visible()
    # Step 1: the cart.
    found = axe_scanner.severe_violations()

    checkout.cart.proceed.click()
    Verify.element(checkout.sign_in.sign_in, Check.SIGN_IN_BUTTON).is_visible()
    # Step 2: signing in.
    found += axe_scanner.severe_violations()

    checkout.sign_in.guest_tab.click()
    Verify.element(checkout.sign_in.submit, Check.SIGN_IN_BUTTON).is_visible()
    # Step 2 again, with the form for guests.
    found += axe_scanner.severe_violations()

    checkout.sign_in.continue_as(guest)
    checkout.sign_in.proceed_as_guest.click()
    checkout.address.look_up(MOCKED_ADDRESS)
    Verify.element(checkout.address.proceed, Check.PROCEED).is_enabled()
    # Step 3: the address.
    found += axe_scanner.severe_violations()

    checkout.address.proceed.click()
    checkout.payment.choose(CREDIT_CARD.method)
    checkout.payment.detail(next(iter(CREDIT_CARD.details))).wait_for()
    # Step 4: the payment, with the fields of a credit card.
    found += axe_scanner.severe_violations()

    new = [item for item in found if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
