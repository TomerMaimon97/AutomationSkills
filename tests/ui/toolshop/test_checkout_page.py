"""UI tests of the Toolshop checkout page.

Tests without ``private_only`` may run on the live shop. The ``checkout_page`` fixture stops
every order in them that no mock answers, and fails the test.
"""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import ApiPath, Defect, Key, UrlPattern
from resources.test_data.toolshop.cart_page import LOCATED_RENTAL_WITH_ORDINARY, TWO_ECO_FRIENDLY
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
from src.pages.toolshop.account_page import AccountPage
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop.login_page import LoginPage
from src.shared.types.environment import Availability, Environment
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def cart(cart_builder: CartBuilder) -> FilledCart:
    """Return a cart with one ordinary product."""
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    return cart_builder.fill_with(CartEntry(product=product, quantity=STARTING_QUANTITY))


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0113")
@pytest.mark.requirement("CHECKOUT-01")
@pytest.mark.parametrize(
    "basket",
    [LOCATED_RENTAL_WITH_ORDINARY, TWO_ECO_FRIENDLY],
    ids=[LOCATED_RENTAL_WITH_ORDINARY.name, TWO_ECO_FRIENDLY.name],
)
def test_cart_step_shows_lines_discounts_and_total(
    cart_builder: CartBuilder, checkout_page: CheckoutPage, basket: Basket
) -> None:
    discount = NO_LOCATION_DISCOUNT
    if basket.location is not None:
        discount = cart_builder.location_discount(basket.location)
    filled = cart_builder.fill(basket)

    checkout_page.open_with(filled.id)

    step = checkout_page.cart
    Verify.element(step.rows, Check.CART_LINES).has_count(len(filled.entries))
    for index, entry in enumerate(filled.entries):
        line = step.line(index)
        Verify.element(line.title, Check.PRODUCT_NAME).contains_text(entry.product.name)
        Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value(str(entry.quantity))
        unit_prices = [entry.product.price]
        if basket.location is not None:
            unit_prices.append(discount.price(entry.product.price))
        expected_prices = [*unit_prices, *(price * entry.quantity for price in unit_prices)]
        shown = line.amounts
        Verify.value(len(shown), Check.LINE_AMOUNTS).equals(len(expected_prices))
        for actual, expected in zip(shown, expected_prices, strict=True):
            Verify.value(actual, Check.LINE_AMOUNT).is_near(expected, SHOWN_AMOUNT)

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
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0114")
@pytest.mark.requirement("CHECKOUT-02")
@pytest.mark.parametrize("case", QUANTITY_CASES, ids=[case.entered for case in QUANTITY_CASES])
def test_quantity_outside_the_range_is_corrected(
    cart_builder: CartBuilder,
    cart: FilledCart,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
    case: QuantityCase,
) -> None:
    checkout_page.open_with(cart.id)

    with network.expect_response(UrlPattern.CART_QUANTITY) as answer:
        checkout_page.cart.enter_quantity(case.entered)

    message = checkout_page.messages.filter(has_text=case.message)
    Verify.element(message, Check.MESSAGE).is_visible()
    Verify.element(checkout_page.cart.line().quantity, Check.PRODUCT_QUANTITY).has_value(
        str(case.corrected)
    )
    Verify.response(answer.value).has_status(200)
    (entry,) = cart.entries
    Verify.value(cart_builder.read(cart.id).quantities, Check.CART_LINES).equals(
        [(entry.product.id, case.corrected)]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0115")
@pytest.mark.requirement("CHECKOUT-03")
def test_removing_the_last_product_ends_the_checkout(
    cart: FilledCart, checkout_page: CheckoutPage
) -> None:
    checkout_page.open_with(cart.id)
    Verify.element(checkout_page.cart.proceed, Check.PROCEED).is_visible()

    checkout_page.cart.remove_product()

    Verify.element(checkout_page.cart.empty_message, Check.EMPTY_CART).has_texts([EMPTY_CART])
    Verify.element(checkout_page.cart.proceed, Check.PROCEED).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout")
@pytest.mark.testcase("TC-0116")
@pytest.mark.requirement("CHECKOUT-05")
def test_guest_form_names_what_is_wrong(
    cart: FilledCart, checkout_page: CheckoutPage, guest: Guest
) -> None:
    form = checkout_page.sign_in
    checkout_page.open_with(cart.id)
    checkout_page.go_to_guest_form()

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
@pytest.mark.requires_feature("carts", "products", "users")
@pytest.mark.testcase("TC-0117")
@pytest.mark.requirement("CHECKOUT-06")
def test_signing_in_during_checkout_keeps_the_cart(
    cart: FilledCart,
    checkout_page: CheckoutPage,
    login_page: LoginPage,
    account_page: AccountPage,
    account: Account,
) -> None:
    checkout_page.open_with(cart.id)
    checkout_page.cart.proceed.click()

    # The checkout shows the same form as the login page.
    login_page.sign_in(account)

    Verify.element(checkout_page.sign_in.proceed, Check.PROCEED).is_visible()
    Verify.element(account_page.menu, Check.ACCOUNT_MENU).has_texts([account.full_name])
    Verify.page(checkout_page.page).is_at(CheckoutPage.path)

    checkout_page.cart_link.click()

    (entry,) = cart.entries
    line = checkout_page.cart.line()
    Verify.element(checkout_page.cart.rows, Check.CART_LINES).has_count(1)
    Verify.element(line.title, Check.PRODUCT_NAME).is_visible().contains_text(entry.product.name)
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).has_value(str(entry.quantity))


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout")
@pytest.mark.testcase("TC-0118")
@pytest.mark.requirement("CHECKOUT-07")
@pytest.mark.parametrize("missing", list(AddressField))
def test_address_step_needs_every_required_field(
    cart: FilledCart,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
    guest: Guest,
    missing: AddressField,
) -> None:
    # A found address would replace what the test enters, at a moment that it cannot know.
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, NO_ADDRESS_FOUND, status=404)
    checkout_page.open_with(cart.id)
    checkout_page.go_to_address(guest)
    complete = MOCKED_ADDRESS.fields

    if missing is AddressField.COUNTRY:
        # It cannot be emptied once chosen, so it is left out first and chosen last.
        checkout_page.address.enter({name: complete[name] for name in complete if name != missing})
        Verify.element(checkout_page.address.proceed, Check.PROCEED).is_disabled()
        checkout_page.address.enter({missing: complete[missing]})
        Verify.element(checkout_page.address.proceed, Check.PROCEED).is_enabled()
        return

    checkout_page.address.enter(complete)
    Verify.element(checkout_page.address.proceed, Check.PROCEED).is_enabled()
    checkout_page.address.enter({missing: ""})
    Verify.element(checkout_page.address.proceed, Check.PROCEED).is_disabled()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0119")
@pytest.mark.requirement("CHECKOUT-08")
def test_postcode_and_house_number_fill_in_the_address(
    cart: FilledCart, checkout_page: CheckoutPage, network: BrowserNetwork, guest: Guest
) -> None:
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart.id)
    checkout_page.go_to_address(guest)

    with network.expect_request(UrlPattern.POSTCODE_LOOKUP) as lookup:
        checkout_page.address.look_up(MOCKED_ADDRESS)

    Verify.request(lookup.value).asks_for(MOCKED_ADDRESS.lookup_query)
    fields = checkout_page.address.fields
    Verify.element(fields[AddressField.STREET], Check.STREET).has_value(MOCKED_ADDRESS.street)
    Verify.element(fields[AddressField.CITY], Check.CITY).has_value(MOCKED_ADDRESS.city)
    Verify.element(fields[AddressField.STATE], Check.STATE).has_value(MOCKED_ADDRESS.state)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0120")
@pytest.mark.requirement("CHECKOUT-07")
def test_order_contains_the_house_number(
    cart: FilledCart, checkout_page: CheckoutPage, network: BrowserNetwork, guest: Guest
) -> None:
    network.mock_json(UrlPattern.ORDERS, MOCKED_ORDER)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart.id)
    checkout_page.go_to_payment(guest, MOCKED_ADDRESS)
    checkout_page.payment.approve(CASH_ON_DELIVERY)

    with network.expect_request(UrlPattern.ORDERS) as order:
        checkout_page.payment.place_order()

    address = Verify.request(order.value).sends_fields(ORDER_ADDRESS_PREFIX).values()
    Verify.items(list(address)).includes(MOCKED_ADDRESS.street)
    with KnownDefect(Defect.CHECKOUT_HOUSE_NUMBER):
        Verify.items(" ".join(map(str, address))).includes(MOCKED_ADDRESS.house_number)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0122")
@pytest.mark.requirement("CHECKOUT-11", "CHECKOUT-12", "CHECKOUT-13", "CHECKOUT-14")
@pytest.mark.parametrize(
    "payment",
    [BANK_TRANSFER, CREDIT_CARD, GIFT_CARD, INSTALMENTS],
    ids=lambda payment: payment.method,
)
def test_untouched_payment_details_cannot_be_confirmed(  # noqa: PLR0913, PLR0917 - fixtures
    cart: FilledCart,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
    guest: Guest,
    payment: Payment,
    environment: Environment,
) -> None:
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart.id)
    checkout_page.go_to_payment(guest, MOCKED_ADDRESS)
    step = checkout_page.payment

    step.choose(payment.method)
    step.detail(next(iter(payment.details))).wait_for()
    # Read now and checked last, because a known defect ends the test.
    enabled_at_first = step.confirm.is_enabled
    step.enter_details(payment)
    Verify.element(step.confirm, Check.CONFIRM).is_enabled()

    # The live shop has it only for credit cards; the older private copy has it for each method.
    exists = payment is CREDIT_CARD or environment.availability is Availability.PRIVATE
    with KnownDefect(Defect.CHECKOUT_UNTOUCHED_PAYMENT, exists=exists):
        Verify.value(enabled_at_first, Check.CONFIRM_ENABLED).equals(expected=False)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0123")
@pytest.mark.requirement("CHECKOUT-19")
def test_another_payment_method_needs_a_new_approval(
    cart: FilledCart,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
    environment: Environment,
    guest: Guest,
) -> None:
    network.mock_json(UrlPattern.ORDERS, MOCKED_ORDER)
    network.mock_json(UrlPattern.PAYMENT_CHECK, PAYMENT_ACCEPTED)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart.id)
    checkout_page.go_to_payment(guest, MOCKED_ADDRESS)
    step = checkout_page.payment
    step.approve(CASH_ON_DELIVERY)
    step.choose(GIFT_CARD.method)
    step.enter_details(GIFT_CARD)

    network.mock_json(UrlPattern.PAYMENT_CHECK, NEWLY_ACCEPTED)
    sent = network.record_changes(environment.api_url or "")
    with network.expect_response(UrlPattern.PAYMENT_CHECK_OR_ORDER) as answer:
        step.confirm.click()

    Verify.response(answer.value).is_successful()
    # Without waiting for what follows the answer, an order sent just after it would be missed.
    outcome = step.outcome.filter(has_text=APPROVED_OR_ORDERED)
    Verify.element(outcome, Check.PAYMENT_OUTCOME).is_visible()
    relevant = [request for request in sent if request.startswith(PAYMENT_OR_ORDER_REQUESTS)]
    with KnownDefect(Defect.CHECKOUT_STALE_APPROVAL):
        Verify.value(relevant, Check.SENT_REQUESTS).equals([PAYMENT_CHECK_REQUEST])
        Verify.element(step.confirmation, Check.ORDER_CONFIRMATION).has_count(0)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0124")
@pytest.mark.requirement("CHECKOUT-10")
@pytest.mark.parametrize("refusal", REFUSED_ORDERS, ids=[case.name for case in REFUSED_ORDERS])
def test_refused_order_is_not_shown_as_paid(
    cart: FilledCart,
    checkout_page: CheckoutPage,
    network: BrowserNetwork,
    guest: Guest,
    refusal: RefusedOrder,
) -> None:
    if refusal.status is None:
        network.mock_no_answer(UrlPattern.ORDERS)
    else:
        network.mock_json(UrlPattern.ORDERS, ORDER_ERROR, status=refusal.status)
    network.mock_json(UrlPattern.PAYMENT_CHECK, PAYMENT_ACCEPTED)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    checkout_page.open_with(cart.id)
    checkout_page.go_to_payment(guest, MOCKED_ADDRESS)
    step = checkout_page.payment
    step.approve(CASH_ON_DELIVERY)

    if refusal.status is None:
        with network.expect_no_answer(ApiPath.INVOICES):
            step.place_order()
    else:
        with network.expect_response(UrlPattern.ORDERS) as answer:
            step.place_order()
        Verify.response(answer.value).has_status(refusal.status)

    Verify.element(step.confirm, Check.CONFIRM).is_visible()
    Verify.element(step.confirmation, Check.ORDER_CONFIRMATION).has_count(0)
    with KnownDefect(Defect.CHECKOUT_REFUSED_ORDER):
        Verify.element(step.error, Check.ERROR).is_visible()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0130")
@pytest.mark.requirement("CHECKOUT-21", "CHECKOUT-03")
def test_product_can_be_removed_with_the_keyboard(
    cart: FilledCart, checkout_page: CheckoutPage
) -> None:
    checkout_page.open_with(cart.id)
    line = checkout_page.cart.line()
    line.quantity.focus()
    Verify.element(line.quantity, Check.PRODUCT_QUANTITY).is_focused()
    Verify.element(line.remove, Check.REMOVE).is_visible()

    checkout_page.page.press(Key.TAB)

    with KnownDefect(Defect.CHECKOUT_REMOVE_BY_KEYBOARD):
        Verify.element(line.remove, Check.REMOVE).is_focused()
        checkout_page.page.press(Key.ENTER)
        Verify.element(checkout_page.cart.empty_message, Check.EMPTY_CART).has_texts([EMPTY_CART])
