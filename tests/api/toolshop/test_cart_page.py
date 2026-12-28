"""API tests of the Toolshop cart, and of the order amounts that follow from it."""

from decimal import Decimal

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import (
    AMSTERDAM,
    INVALID_QUANTITIES,
    LOCATED_BASKETS,
    LOCATED_RENTAL_WITH_ORDINARY,
    ORDER_BASKETS,
    ORDINARY_ONLY,
    RENTAL_PERCENTAGE,
    RENTAL_WITH_ORDINARY,
    RENTALS_ONLY,
    TEXT_LOCATION,
    UNKNOWN_PRODUCT_ID,
)
from resources.test_data.toolshop.invoices_page import HALF_A_CENT
from resources.test_data.toolshop.payment_page import CASH_ON_DELIVERY
from resources.types.toolshop.cart_page import Basket, OrderAmounts
from resources.types.toolshop.invoices_page import Guest, Order
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Address
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.refusal import FieldErrors
from src.backend.types.toolshop.cart_page import CartEntry
from src.backend.types.toolshop.invoices_page import Invoice
from tests.fixtures.cart_builder import CartBuilder
from utilities.known_defect import KnownDefect
from utilities.types.json import Json
from utilities.types.response import Response
from utilities.verifications.verify import Verify


def verify_refused(response: Response, field: str) -> None:
    """Verify that a request was refused because of one field only."""
    errors = Verify.response(response).has_status(422).fits(FieldErrors).errors
    Verify.value(set(errors), Check.WRONG_FIELDS).equals({field})


def verify_amounts(response: Response, expected: OrderAmounts) -> None:
    """Verify every amount of an order."""
    invoice = Verify.response(response).is_successful().fits(Invoice)
    for actual, exact, description in (
        (invoice.subtotal, expected.subtotal, Check.SUBTOTAL),
        (invoice.additional_discount_amount, expected.rental_discount, Check.RENTAL_DISCOUNT),
        (invoice.eco_discount_amount, expected.eco_discount, Check.ECO_DISCOUNT),
        (invoice.total, expected.total, Check.ORDER_TOTAL),
    ):
        Verify.value(actual, description).is_near(exact, HALF_A_CENT)


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0100")
@pytest.mark.requirement("CART-01")
def test_new_cart_is_empty(cart_builder: CartBuilder) -> None:
    first, second = cart_builder.empty(), cart_builder.empty()

    cart = cart_builder.read(first)
    Verify.value(cart.id, Check.CART_ID).equals(first).differs_from(second)
    Verify.value(cart.quantities, Check.CART_LINES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0101")
@pytest.mark.requirement("CART-02")
def test_adding_a_product_again_raises_its_quantity(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder
) -> None:
    repeated, other = cart_builder.products(ProductKind.ORDINARY, 2)
    cart_id = cart_builder.empty()

    for product, quantity in ((repeated, 2), (repeated, 3), (other, 1)):
        Verify.response(toolshop_api.cart.add(cart_id, product.id, quantity)).has_status(200)

    Verify.value(cart_builder.read(cart_id).quantities, Check.CART_LINES).equals(
        sorted([(repeated.id, 5), (other.id, 1)])
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0102")
@pytest.mark.requirement("CART-03")
@pytest.mark.parametrize("quantity", [1, 99])
def test_changing_a_quantity_replaces_it(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder, quantity: int
) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    cart = cart_builder.fill_with(CartEntry(product=product, quantity=5))

    changed = toolshop_api.cart.change_quantity(cart.id, product.id, quantity)

    Verify.response(changed).has_status(200)
    Verify.value(cart_builder.read(cart.id).quantities, Check.CART_LINES).equals(
        [(product.id, quantity)]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0103")
@pytest.mark.requirement("CART-04")
@pytest.mark.parametrize("quantity", INVALID_QUANTITIES)
def test_invalid_quantity_is_refused(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder, quantity: Json
) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    cart = cart_builder.fill_with(CartEntry(product=product, quantity=2))

    for send in (toolshop_api.cart.add, toolshop_api.cart.change_quantity):
        verify_refused(send(cart.id, product.id, quantity), "quantity")
        Verify.value(cart_builder.read(cart.id).quantities, Check.CART_LINES).equals(
            cart.quantities
        )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0104")
@pytest.mark.requirement("CART-07")
def test_unknown_product_is_refused(toolshop_api: ToolshopApi, cart_builder: CartBuilder) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    cart = cart_builder.fill_with(CartEntry(product=product, quantity=2))

    for send in (toolshop_api.cart.add, toolshop_api.cart.change_quantity):
        verify_refused(send(cart.id, UNKNOWN_PRODUCT_ID, 1), "product_id")
        Verify.value(cart_builder.read(cart.id).quantities, Check.CART_LINES).equals(
            cart.quantities
        )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0105")
@pytest.mark.requirement("CART-08")
def test_removing_a_product_leaves_the_others(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder
) -> None:
    removed, kept = cart_builder.products(ProductKind.ORDINARY, 2)
    cart = cart_builder.fill_with(
        CartEntry(product=removed, quantity=1), CartEntry(product=kept, quantity=3)
    )

    Verify.response(toolshop_api.cart.remove(cart.id, removed.id)).has_status(204)

    Verify.value(cart_builder.read(cart.id).quantities, Check.CART_LINES).equals([(kept.id, 3)])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0106")
@pytest.mark.requirement("CART-11")
def test_deleted_cart_cannot_be_used(toolshop_api: ToolshopApi, cart_builder: CartBuilder) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    cart = cart_builder.fill_with(CartEntry(product=product, quantity=1))

    Verify.response(toolshop_api.cart.delete(cart.id)).has_status(204)

    Verify.response(toolshop_api.cart.read(cart.id)).has_status(404)
    Verify.response(toolshop_api.cart.add(cart.id, product.id)).has_status(404)
    Verify.response(toolshop_api.cart.delete(cart.id)).has_status(404)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0107")
@pytest.mark.requirement("CART-13")
@pytest.mark.parametrize(
    ("basket", "percentage"),
    [(RENTAL_WITH_ORDINARY, RENTAL_PERCENTAGE), (RENTALS_ONLY, None), (ORDINARY_ONLY, None)],
    ids=[RENTAL_WITH_ORDINARY.name, RENTALS_ONLY.name, ORDINARY_ONLY.name],
)
def test_only_a_mixed_cart_gets_the_rental_discount(
    cart_builder: CartBuilder, basket: Basket, percentage: Decimal | None
) -> None:
    filled = cart_builder.fill(basket)

    cart = cart_builder.read(filled.id)
    Verify.value(cart.quantities, Check.CART_LINES).equals(filled.quantities)
    Verify.value(cart.additional_discount_percentage, Check.CART_DISCOUNT).equals(percentage)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0108")
@pytest.mark.requirement("CART-14")
@pytest.mark.parametrize("removed", [0, 1], ids=["rental removed", "other product removed"])
def test_rental_discount_ends_when_the_mix_ends(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder, removed: int
) -> None:
    filled = cart_builder.fill(RENTAL_WITH_ORDINARY)
    mixed = cart_builder.read(filled.id)
    Verify.value(mixed.additional_discount_percentage, Check.CART_DISCOUNT).equals(
        RENTAL_PERCENTAGE
    )

    response = toolshop_api.cart.remove(filled.id, filled.entries[removed].product.id)

    Verify.response(response).has_status(204)
    left = cart_builder.read(filled.id)
    Verify.value(len(left.cart_items), Check.CART_LINES).equals(1)
    Verify.value(left.additional_discount_percentage, Check.CART_DISCOUNT).equals(None)


@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0109")
@pytest.mark.requirement("CART-12", "CART-13", "CART-15")
@pytest.mark.parametrize("basket", ORDER_BASKETS, ids=[basket.name for basket in ORDER_BASKETS])
def test_order_total_follows_the_discounts(
    cart_builder: CartBuilder,
    toolshop_api: ToolshopApi,
    billing_address: Address,
    guest: Guest,
    basket: Basket,
) -> None:
    cart = cart_builder.fill(basket)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)

    response = toolshop_api.invoices.place_guest_order(order, guest)

    verify_amounts(response, OrderAmounts.of(basket, cart.subtotal()))


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "products")
@pytest.mark.testcase("TC-0110")
@pytest.mark.requirement("CART-16", "CART-17")
def test_location_discount_applies_to_each_unit_price(cart_builder: CartBuilder) -> None:
    # Without rounding, most prices would give the same answer and prove nothing about it.
    discount = cart_builder.location_discount(AMSTERDAM)
    filled = cart_builder.fill_rounded(LOCATED_RENTAL_WITH_ORDINARY, discount)
    prices = {entry.product.id: entry.product.price for entry in filled.entries}

    lines = cart_builder.read(filled.id).cart_items
    Verify.value(sorted(line.product_id for line in lines), Check.PRODUCT_IDS).equals(
        sorted(prices)
    )
    for line in lines:
        Verify.value(line.discount_percentage, Check.LINE_DISCOUNTS).equals(discount.percentage)
        Verify.value(line.discounted_price, Check.LOCATION_PRICES).equals(
            discount.price(prices[line.product_id])
        )

    plain = cart_builder.fill_with(*filled.entries)
    plain_lines = cart_builder.read(plain.id).cart_items
    Verify.value(
        [(line.discount_percentage, line.discounted_price) for line in plain_lines],
        Check.LINE_DISCOUNTS,
    ).equals([(None, None)] * len(filled.entries))


@pytest.mark.private_only
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0111")
@pytest.mark.requirement("CART-19")
def test_location_that_is_not_a_number_is_refused(
    toolshop_api: ToolshopApi, cart_builder: CartBuilder
) -> None:
    cart_builder.empty(AMSTERDAM)

    response = toolshop_api.cart.create(TEXT_LOCATION)

    # Accepting the text would be another defect than the known crash.
    Verify.value(response.status, Check.STATUS).differs_from(201)
    with KnownDefect(Defect.CART_LOCATION):
        Verify.response(response).has_status(422)


@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "guest_checkout", "postcode_lookup")
@pytest.mark.testcase("TC-0112")
@pytest.mark.requirement("CART-12", "CART-16", "CART-17", "CART-18")
@pytest.mark.parametrize("basket", LOCATED_BASKETS, ids=[basket.name for basket in LOCATED_BASKETS])
def test_order_total_with_a_location_discount(
    cart_builder: CartBuilder,
    toolshop_api: ToolshopApi,
    billing_address: Address,
    guest: Guest,
    basket: Basket,
) -> None:
    discount = cart_builder.location_discount(AMSTERDAM)
    cart = cart_builder.fill_rounded(basket, discount)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)

    response = toolshop_api.invoices.place_guest_order(order, guest)

    verify_amounts(response, OrderAmounts.of(basket, cart.subtotal(discount)))
