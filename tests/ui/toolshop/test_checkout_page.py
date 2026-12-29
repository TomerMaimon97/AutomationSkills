"""UI tests of the Toolshop checkout page.

Tests without ``private_only`` may run on the live shop. ``toolshop.checkout`` stops
every order in them that no mock answers, and fails the test.
"""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import ApiPath, Defect, Key, UrlPattern
from resources.test_data.toolshop.cart_page import SHOWN_BASKETS
from resources.test_data.toolshop.checkout_page import (
    APPROVED_OR_ORDERED,
    EMAIL_INVALID,
    EMAIL_MISSING,
    EMPTY_CART,
    FIRST_NAME_MISSING,
    LAST_NAME_MISSING,
    MALFORMED_EMAIL,
    MOCKED_ADDRESS,
    MOCKED_ORDER,
    NEWLY_ACCEPTED,
    NO_ADDRESS_FOUND,
    ORDER_ADDRESS_PREFIX,
    ORDER_ERROR,
    PAYMENT_ACCEPTED,
    PAYMENT_CHECK_REQUEST,
    PAYMENT_OR_ORDER_REQUESTS,
    QUANTITY_CASES,
    REFUSED_ORDERS,
    SHOWN_AMOUNT,
    STARTING_QUANTITY,
)
from resources.test_data.toolshop.payment_page import (
    BANK_TRANSFER,
    CASH_ON_DELIVERY,
    CREDIT_CARD,
    GIFT_CARD,
    INSTALMENTS,
)
from resources.types.toolshop.cart_page import NO_LOCATION_DISCOUNT, Basket, OrderAmounts
from resources.types.toolshop.checkout_page import AddressField, QuantityCase, RefusedOrder
from resources.types.toolshop.invoices_page import Guest
from resources.types.toolshop.payment_page import Payment
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Account
from src.backend.types.toolshop.cart_page import CartEntry, FilledCart
from src.components.money import Money
from src.pages.toolshop.checkout_page import CheckoutPage
from src.shared.types.environment import Availability
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def cart(toolshop: ToolshopManager) -> FilledCart:
    """Return a cart with one ordinary product."""
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    return toolshop.carts.fill_with(CartEntry(product=product, quantity=STARTING_QUANTITY))


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0113")
@pytest.mark.parametrize("basket", SHOWN_BASKETS, ids=[basket.name for basket in SHOWN_BASKETS])
def test_cart_step_shows_lines_discounts_and_total(
    toolshop: ToolshopManager, basket: Basket
) -> None:
    """The cart step shows the right products, prices, discounts and total.

    Flow: fill a cart through the API, open the checkout, check each line and then the amounts.
    """
    # The price of a rental depends on where it is rented.
    discount = NO_LOCATION_DISCOUNT
    if basket.location is not None:
        discount = toolshop.carts.location_discount(basket.location)
    filled = toolshop.carts.fill(basket)

    toolshop.checkout.open_with(filled.id)

    step = toolshop.checkout.cart
    Verify.element(step.rows, Check.CART_LINES).has_count(len(filled.entries))
    for index, entry in enumerate(filled.entries):
        line = step.line(index)
        Verify.element(line.title, Check.PRODUCT_NAME).contains_text(entry.product.name)
        Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value(str(entry.quantity))
        # A line shows its price per piece and in total, and both again if there is a discount.
        unit_prices = [entry.product.price]
        if basket.location is not None:
            unit_prices.append(discount.price(entry.product.price))
        expected_prices = [*unit_prices, *(price * entry.quantity for price in unit_prices)]
        shown = line.amounts
        Verify.value(len(shown), Check.LINE_AMOUNTS).equals(len(expected_prices))
        for actual, expected in zip(shown, expected_prices, strict=True):
            Verify.value(actual, Check.LINE_AMOUNT).is_near(expected, SHOWN_AMOUNT)

    # A discount that does not apply must not be shown at all.
    amounts = OrderAmounts.of(basket, filled.subtotal(discount))
    for element, exact, description in (
        (step.subtotal, amounts.subtotal, Check.SUBTOTAL),
        (step.rental_discount, amounts.rental_discount, Check.RENTAL_DISCOUNT),
        (step.eco_discount, amounts.eco_discount, Check.ECO_DISCOUNT),
        (step.total, amounts.total, Check.ORDER_TOTAL),
    ):
        Verify.element(element, description).has_count(1 if exact else 0)
        if exact:
            Verify.value(Money.read(element.text), description).is_near(exact, SHOWN_AMOUNT)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0114")
@pytest.mark.parametrize("case", QUANTITY_CASES, ids=[case.entered for case in QUANTITY_CASES])
def test_quantity_outside_the_range_is_corrected(
    toolshop: ToolshopManager, cart: FilledCart, case: QuantityCase
) -> None:
    """A quantity outside the allowed range is corrected, on the page and in the stored cart.

    Flow: enter the quantity, check the message and the corrected number, then read the cart.
    """
    checkout = toolshop.checkout
    checkout.open_with(cart.id)

    with toolshop.network.expect_response(UrlPattern.CART_QUANTITY) as answer:
        checkout.cart.enter_quantity(case.entered)

    message = checkout.messages.filter(has_text=case.message)
    Verify.element(message, Check.MESSAGE).is_visible()
    Verify.element(checkout.cart.line().quantity, Check.PRODUCT_QUANTITY).has_value(
        str(case.corrected)
    )
    Verify.response(answer.value).has_status(200)
    (entry,) = cart.entries
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(
        [(entry.product.id, case.corrected)]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0115")
def test_removing_the_last_product_ends_the_checkout(
    toolshop: ToolshopManager, cart: FilledCart
) -> None:
    """Without products, the checkout says that the cart is empty and cannot continue."""
    checkout = toolshop.checkout
    checkout.open_with(cart.id)
    Verify.element(checkout.cart.proceed, Check.PROCEED).is_visible()

    checkout.cart.remove_product()

    Verify.element(checkout.cart.empty_message, Check.EMPTY_CART).has_texts([EMPTY_CART])
    Verify.element(checkout.cart.proceed, Check.PROCEED).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout")
@pytest.mark.testcase("TC-0116")
def test_guest_form_names_what_is_wrong(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest
) -> None:
    """The guest form names each mistake, and lets the guest continue once all are corrected.

    Flow: submit the form empty, then with a bad email address, then complete.
    """
    form = toolshop.checkout.sign_in
    toolshop.checkout.open_with(cart.id)
    toolshop.checkout.go_to_guest_form()

    form.submit.click()

    Verify.element(form.email_error, Check.EMAIL_ERROR).has_texts([EMAIL_MISSING])
    Verify.element(form.first_name_error, Check.FIRST_NAME_ERROR).has_texts([FIRST_NAME_MISSING])
    Verify.element(form.last_name_error, Check.LAST_NAME_ERROR).has_texts([LAST_NAME_MISSING])
    Verify.element(form.proceed_as_guest, Check.PROCEED).has_count(0)

    form.continue_as(replace(guest, email=MALFORMED_EMAIL))

    Verify.element(form.email_error, Check.EMAIL_ERROR).has_texts([EMAIL_INVALID])
    Verify.element(form.first_name_error, Check.FIRST_NAME_ERROR).has_count(0)
    Verify.element(form.last_name_error, Check.LAST_NAME_ERROR).has_count(0)
    Verify.element(form.proceed_as_guest, Check.PROCEED).has_count(0)

    form.continue_as(guest)

    Verify.element(form.proceed_as_guest, Check.PROCEED).is_visible()


@pytest.mark.private_only
@pytest.mark.testcase("TC-0117")
def test_signing_in_during_checkout_keeps_the_cart(
    toolshop: ToolshopManager, cart: FilledCart, account: Account
) -> None:
    """Signing in during the checkout keeps the cart, and stays on the checkout page.

    Flow: open a filled cart, sign in at the second step, go back and check the product.
    """
    checkout = toolshop.checkout
    checkout.open_with(cart.id)
    checkout.cart.proceed.click()

    # The checkout shows the same form as the login page.
    toolshop.ui.login.sign_in(account)

    Verify.element(checkout.sign_in.proceed, Check.PROCEED).is_visible()
    Verify.element(toolshop.ui.account.menu, Check.ACCOUNT_MENU).has_texts([account.full_name])
    Verify.page(checkout.page).is_at(CheckoutPage.path)

    checkout.cart_link.click()

    (entry,) = cart.entries
    line = checkout.cart.line()
    Verify.element(checkout.cart.rows, Check.CART_LINES).has_count(1)
    Verify.element(line.title, Check.PRODUCT_NAME).is_visible().contains_text(entry.product.name)
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value(str(entry.quantity))


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout")
@pytest.mark.testcase("TC-0118")
@pytest.mark.parametrize("missing", list(AddressField))
def test_address_step_needs_every_required_field(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest, missing: AddressField
) -> None:
    """The address step cannot be completed while a required field is empty.

    Flow: fill in every field, empty one, and check that the next step is closed.
    """
    checkout = toolshop.checkout
    # A found address would replace what the test enters, at a moment that it cannot know.
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, NO_ADDRESS_FOUND, status=404)
    checkout.open_with(cart.id)
    checkout.go_to_address(guest)
    complete = MOCKED_ADDRESS.fields

    if missing is AddressField.COUNTRY:
        # It cannot be emptied once chosen, so it is left out first and chosen last.
        checkout.address.enter({name: complete[name] for name in complete if name != missing})
        Verify.element(checkout.address.proceed, Check.PROCEED).is_disabled()
        checkout.address.enter({missing: complete[missing]})
        Verify.element(checkout.address.proceed, Check.PROCEED).is_enabled()
        return

    checkout.address.enter(complete)
    Verify.element(checkout.address.proceed, Check.PROCEED).is_enabled()
    checkout.address.enter({missing: ""})
    Verify.element(checkout.address.proceed, Check.PROCEED).is_disabled()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0119")
def test_postcode_and_house_number_fill_in_the_address(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest
) -> None:
    """A postcode and house number fill in the street, city and state.

    Flow: mock the lookup, enter the two values, check the request and then the filled fields.
    """
    checkout = toolshop.checkout
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout.open_with(cart.id)
    checkout.go_to_address(guest)

    with toolshop.network.expect_request(UrlPattern.POSTCODE_LOOKUP) as lookup:
        checkout.address.look_up(MOCKED_ADDRESS)

    Verify.request(lookup.value).asks_for(MOCKED_ADDRESS.lookup_query)
    fields = checkout.address.fields
    Verify.element(fields[AddressField.STREET], Check.STREET).has_value(MOCKED_ADDRESS.street)
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(MOCKED_ADDRESS.city)
    Verify.element(fields[AddressField.STATE], Check.STATE).has_value(MOCKED_ADDRESS.state)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0120")
def test_order_contains_the_house_number(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest
) -> None:
    """The order that is sent holds the whole address, with the house number.

    Flow: go through the checkout with a mocked order, then read the address in the request.
    """
    checkout = toolshop.checkout
    toolshop.network.mock_json(UrlPattern.ORDERS, MOCKED_ORDER)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout.open_with(cart.id)
    checkout.go_to_payment(guest, MOCKED_ADDRESS)
    checkout.payment.approve(CASH_ON_DELIVERY)

    with toolshop.network.expect_request(UrlPattern.ORDERS) as order:
        checkout.payment.place_order()

    address = Verify.request(order.value).sends_fields(ORDER_ADDRESS_PREFIX).values()
    Verify.items(list(address)).includes(MOCKED_ADDRESS.street)
    # Known bug: the house number is left out of the order.
    with KnownDefect(Defect.CHECKOUT_HOUSE_NUMBER):
        Verify.items(" ".join(map(str, address))).includes(MOCKED_ADDRESS.house_number)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0122")
@pytest.mark.parametrize(
    "payment",
    [BANK_TRANSFER, CREDIT_CARD, GIFT_CARD, INSTALMENTS],
    ids=lambda payment: payment.method,
)
def test_untouched_payment_details_cannot_be_confirmed(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest, payment: Payment
) -> None:
    """A payment cannot be confirmed before its details are filled in.

    Flow: choose a method, read the state of the button, fill in the details, check both states.
    """
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.checkout.open_with(cart.id)
    toolshop.checkout.go_to_payment(guest, MOCKED_ADDRESS)
    step = toolshop.checkout.payment

    step.choose(payment.method)
    step.detail(next(iter(payment.details))).wait_for()
    # Read now and checked last, because a known defect ends the test.
    enabled_at_first = step.confirm.is_enabled
    step.enter_details(payment)
    Verify.element(step.confirm, Check.CONFIRM).is_enabled()

    # The live shop has it only for credit cards; the older private copy has it for each method.
    exists = payment is CREDIT_CARD or toolshop.environment.availability is Availability.PRIVATE
    with KnownDefect(Defect.CHECKOUT_UNTOUCHED_PAYMENT, exists=exists):
        Verify.value(enabled_at_first, Check.CONFIRM_ENABLED).equals(expected=False)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0123")
def test_another_payment_method_needs_a_new_approval(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest
) -> None:
    """A payment method chosen after an approval needs an approval of its own.

    Flow: approve cash on delivery, change to a gift card, confirm, then check that only the
    payment was sent and no order.
    """
    toolshop.network.mock_json(UrlPattern.ORDERS, MOCKED_ORDER)
    toolshop.network.mock_json(UrlPattern.PAYMENT_CHECK, PAYMENT_ACCEPTED)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.checkout.open_with(cart.id)
    toolshop.checkout.go_to_payment(guest, MOCKED_ADDRESS)
    step = toolshop.checkout.payment
    step.approve(CASH_ON_DELIVERY)
    step.choose(GIFT_CARD.method)
    step.enter_details(GIFT_CARD)

    # From here on, another answer and a record of what the shop sends.
    toolshop.network.mock_json(UrlPattern.PAYMENT_CHECK, NEWLY_ACCEPTED)
    sent = toolshop.network.record_changes(toolshop.environment.api_url or "")
    with toolshop.network.expect_response(UrlPattern.PAYMENT_CHECK_OR_ORDER) as answer:
        step.confirm.click()

    Verify.response(answer.value).is_successful()
    # Without waiting for what follows the answer, an order sent just after it would be missed.
    outcome = step.outcome.filter(has_text=APPROVED_OR_ORDERED)
    Verify.element(outcome, Check.PAYMENT_OUTCOME).is_visible()
    relevant = [request for request in sent if request.startswith(PAYMENT_OR_ORDER_REQUESTS)]
    # Known bug: the old approval still counts, so the order is placed at once.
    with KnownDefect(Defect.CHECKOUT_STALE_APPROVAL):
        Verify.value(relevant, Check.SENT_REQUESTS).equals([PAYMENT_CHECK_REQUEST])
        Verify.element(step.confirmation, Check.ORDER_CONFIRMATION).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0124")
@pytest.mark.parametrize("refusal", REFUSED_ORDERS, ids=[case.name for case in REFUSED_ORDERS])
def test_refused_order_is_not_shown_as_paid(
    toolshop: ToolshopManager, cart: FilledCart, guest: Guest, refusal: RefusedOrder
) -> None:
    """An order that fails is not confirmed, and the customer sees an error.

    Flow: mock a failed or missing answer, place the order, then check what the page says.
    """
    # The server fails, or never answers at all.
    if refusal.status is None:
        toolshop.network.mock_no_answer(UrlPattern.ORDERS)
    else:
        toolshop.network.mock_json(UrlPattern.ORDERS, ORDER_ERROR, status=refusal.status)
    toolshop.network.mock_json(UrlPattern.PAYMENT_CHECK, PAYMENT_ACCEPTED)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.checkout.open_with(cart.id)
    toolshop.checkout.go_to_payment(guest, MOCKED_ADDRESS)
    step = toolshop.checkout.payment
    step.approve(CASH_ON_DELIVERY)

    if refusal.status is None:
        with toolshop.network.expect_no_answer(ApiPath.INVOICES):
            step.place_order()
    else:
        with toolshop.network.expect_response(UrlPattern.ORDERS) as answer:
            step.place_order()
        Verify.response(answer.value).has_status(refusal.status)

    Verify.element(step.confirm, Check.CONFIRM).is_visible()
    Verify.element(step.confirmation, Check.ORDER_CONFIRMATION).has_count(0)
    # Known bug: the page shows no error, and still says that the payment was successful.
    with KnownDefect(Defect.CHECKOUT_REFUSED_ORDER):
        Verify.element(step.error, Check.ERROR).is_visible()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0130")
def test_product_can_be_removed_with_the_keyboard(
    toolshop: ToolshopManager, cart: FilledCart
) -> None:
    """A product can be removed from the cart without a mouse.

    Flow: start in the quantity field, press Tab to reach the remove button, press Enter.
    """
    checkout = toolshop.checkout
    checkout.open_with(cart.id)
    line = checkout.cart.line()
    line.quantity.focus()
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).is_focused()
    Verify.element(line.remove, Check.REMOVE).is_visible()

    checkout.page.press(Key.TAB)

    # Known bug: the keyboard cannot reach the remove button.
    with KnownDefect(Defect.CHECKOUT_REMOVE_BY_KEYBOARD):
        Verify.element(line.remove, Check.REMOVE).is_focused()
        checkout.page.press(Key.ENTER)
        Verify.element(checkout.cart.empty_message, Check.EMPTY_CART).has_texts([EMPTY_CART])
