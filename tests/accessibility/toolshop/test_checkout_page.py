"""Accessibility tests of the Toolshop checkout page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.cart_page import ORDINARY_ONLY
from resources.test_data.toolshop.checkout_page import KNOWN_VIOLATIONS, MOCKED_ADDRESS
from resources.test_data.toolshop.payment_page import CREDIT_CARD
from resources.types.toolshop.invoices_page import Guest
from src.pages.toolshop.checkout_page import CheckoutPage
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0129")
@pytest.mark.requirement("CHECKOUT-21")
def test_checkout_has_no_new_severe_accessibility_problems(
    cart_builder: CartBuilder,
    checkout_page: CheckoutPage,
    axe_scanner: AxeScanner,
    network: BrowserNetwork,
    guest: Guest,
) -> None:
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart_builder.fill(ORDINARY_ONLY).id)
    Verify.element(checkout_page.header.cart_badge, Check.CART_BADGE).is_visible()
    found = axe_scanner.severe_violations()

    checkout_page.cart.proceed.click()
    Verify.element(checkout_page.sign_in.sign_in, Check.SIGN_IN_BUTTON).is_visible()
    found += axe_scanner.severe_violations()

    checkout_page.sign_in.guest_tab.click()
    Verify.element(checkout_page.sign_in.submit, Check.SIGN_IN_BUTTON).is_visible()
    found += axe_scanner.severe_violations()

    checkout_page.sign_in.continue_as(guest)
    checkout_page.sign_in.proceed_as_guest.click()
    checkout_page.address.look_up(MOCKED_ADDRESS)
    Verify.element(checkout_page.address.proceed, Check.PROCEED).is_enabled()
    found += axe_scanner.severe_violations()

    checkout_page.address.proceed.click()
    checkout_page.payment.choose(CREDIT_CARD.method)
    checkout_page.payment.detail(next(iter(CREDIT_CARD.details))).wait_for()
    found += axe_scanner.severe_violations()

    new = [item for item in found if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
