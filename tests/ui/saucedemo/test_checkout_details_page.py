"""UI tests of the customer details of a SauceDemo order."""

import pytest

from resources.messages import Check
from resources.test_data.saucedemo.checkout_details_page import CUSTOMER, MISSING_DETAILS
from resources.types.saucedemo.checkout_details_page import MissingDetail
from tests.fixtures.saucedemo_manager import SauceDemoManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0274")
@pytest.mark.parametrize("missing", MISSING_DETAILS, ids=[case.name for case in MISSING_DETAILS])
@pytest.mark.usefixtures("sauce_signed_in")
def test_missing_customer_detail_is_named(sauce: SauceDemoManager, missing: MissingDetail) -> None:
    """The form names the detail that is missing, and the checkout does not go on.

    Flow: put a product in the cart, start the checkout, send the details without one of them.
    """
    sauce.ui.inventory.add(sauce.ui.inventory.products()[0])
    sauce.ui.inventory.open_cart()
    sauce.ui.cart.checkout.click()
    sauce.ui.checkout_details.enter(missing.remove_from(CUSTOMER))

    Verify.element(sauce.ui.checkout_details.error, Check.ERROR).has_texts([missing.reason])
    Verify.page(sauce.ui.page).is_at(sauce.ui.checkout_details.path)
