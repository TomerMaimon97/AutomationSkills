"""API tests of the Toolshop cart, and of the order amounts that follow from it."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.cart_page import (
    AMSTERDAM,
    INVALID_QUANTITIES,
    LOCATED_BASKETS,
    LOCATED_RENTAL_WITH_ORDINARY,
    MIXED_BASKETS,
    ORDER_BASKETS,
    RENTAL_PERCENTAGE,
    RENTAL_WITH_ORDINARY,
    TEXT_LOCATION,
    UNKNOWN_PRODUCT_ID,
)
from resources.test_data.toolshop.invoices_page import HALF_A_CENT
from resources.test_data.toolshop.payment_page import CASH_ON_DELIVERY
from resources.types.toolshop.cart_page import Basket, InvalidQuantity, OrderAmounts
from resources.types.toolshop.invoices_page import Guest, Order
from resources.types.toolshop.products_page import ProductKind
from resources.types.toolshop.users_page import Address
from src.backend.types.refusal import FieldErrors
from src.backend.types.toolshop.cart_page import CartEntry
from src.backend.types.toolshop.invoices_page import Invoice
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0100")
def test_new_cart_is_empty(toolshop: ToolshopManager) -> None:
    """Every new cart is empty and has an ID of its own."""
    first, second = toolshop.carts.empty(), toolshop.carts.empty()

    cart = toolshop.carts.read(first)
    Verify.value(cart.id, Check.CART_ID).equals(first).differs_from(second)
    Verify.value(cart.quantities, Check.CART_LINES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0101")
def test_adding_a_product_again_raises_its_quantity(toolshop: ToolshopManager) -> None:
    """Adding a product that is already in the cart raises its quantity, and adds no second line."""
    repeated, other = toolshop.carts.products(ProductKind.ORDINARY, 2)
    cart_id = toolshop.carts.empty()

    for product, quantity in ((repeated, 2), (repeated, 3), (other, 1)):
        Verify.response(toolshop.api.cart.add(cart_id, product.id, quantity)).has_status(200)

    Verify.value(toolshop.carts.read(cart_id).quantities, Check.CART_LINES).equals(
        sorted([(repeated.id, 5), (other.id, 1)])
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0102")
@pytest.mark.parametrize("quantity", [1, 99])
def test_changing_a_quantity_replaces_it(toolshop: ToolshopManager, quantity: int) -> None:
    """A changed quantity replaces the old one, at both ends of the allowed range."""
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart = toolshop.carts.fill_with(CartEntry(product=product, quantity=5))

    changed = toolshop.api.cart.change_quantity(cart.id, product.id, quantity)

    Verify.response(changed).has_status(200)
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(
        [(product.id, quantity)]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0103")
@pytest.mark.parametrize(
    "invalid", INVALID_QUANTITIES, ids=[case.name for case in INVALID_QUANTITIES]
)
def test_invalid_quantity_is_refused(toolshop: ToolshopManager, invalid: InvalidQuantity) -> None:
    """An invalid quantity is refused, and the cart stays as it was.

    Flow: add a product with the quantity, then change a quantity to it, and read the cart each
    time.
    """
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart = toolshop.carts.fill_with(CartEntry(product=product, quantity=2))

    # Both when adding a product and when changing its quantity.
    refused = toolshop.api.cart.add(cart.id, product.id, invalid.quantity)
    refusal = Verify.response(refused).has_status(422).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals({"quantity"})
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(cart.quantities)

    refused = toolshop.api.cart.change_quantity(cart.id, product.id, invalid.quantity)
    refusal = Verify.response(refused).has_status(422).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals({"quantity"})
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(cart.quantities)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0104")
def test_unknown_product_is_refused(toolshop: ToolshopManager) -> None:
    """A product that does not exist is refused, and the cart stays as it was.

    Flow: add the product, then change its quantity, and read the cart each time.
    """
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart = toolshop.carts.fill_with(CartEntry(product=product, quantity=2))

    # Both when adding a product and when changing its quantity.
    refused = toolshop.api.cart.add(cart.id, UNKNOWN_PRODUCT_ID, 1)
    refusal = Verify.response(refused).has_status(422).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals({"product_id"})
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(cart.quantities)

    refused = toolshop.api.cart.change_quantity(cart.id, UNKNOWN_PRODUCT_ID, 1)
    refusal = Verify.response(refused).has_status(422).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals({"product_id"})
    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals(cart.quantities)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0105")
def test_removing_a_product_leaves_the_others(toolshop: ToolshopManager) -> None:
    """Removing one product leaves the others and their quantities in the cart."""
    removed, kept = toolshop.carts.products(ProductKind.ORDINARY, 2)
    cart = toolshop.carts.fill_with(
        CartEntry(product=removed, quantity=1), CartEntry(product=kept, quantity=3)
    )

    Verify.response(toolshop.api.cart.remove(cart.id, removed.id)).has_status(204)

    Verify.value(toolshop.carts.read(cart.id).quantities, Check.CART_LINES).equals([(kept.id, 3)])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0106")
def test_deleted_cart_cannot_be_used(toolshop: ToolshopManager) -> None:
    """A deleted cart cannot be read, filled or deleted again."""
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    cart = toolshop.carts.fill_with(CartEntry(product=product, quantity=1))

    Verify.response(toolshop.api.cart.delete(cart.id)).has_status(204)

    Verify.response(toolshop.api.cart.read(cart.id)).has_status(404)
    Verify.response(toolshop.api.cart.add(cart.id, product.id)).has_status(404)
    Verify.response(toolshop.api.cart.delete(cart.id)).has_status(404)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0107")
@pytest.mark.parametrize("basket", MIXED_BASKETS, ids=[basket.name for basket in MIXED_BASKETS])
def test_only_a_mixed_cart_gets_the_rental_discount(
    toolshop: ToolshopManager, basket: Basket
) -> None:
    """Only a cart with both a rental and another product gets the rental discount."""
    filled = toolshop.carts.fill(basket)
    percentage = RENTAL_PERCENTAGE if basket.has_rental_discount else None

    cart = toolshop.carts.read(filled.id)
    Verify.value(cart.quantities, Check.CART_LINES).equals(filled.quantities)
    Verify.value(cart.additional_discount_percentage, Check.CART_DISCOUNT).equals(percentage)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0108")
@pytest.mark.parametrize("removed", [0, 1], ids=["rental removed", "other product removed"])
def test_rental_discount_ends_when_the_mix_ends(toolshop: ToolshopManager, removed: int) -> None:
    """The rental discount ends once only rentals, or only other products, are left.

    Flow: check the discount of a mixed cart, remove one of the two products, check it again.
    """
    filled = toolshop.carts.fill(RENTAL_WITH_ORDINARY)
    mixed = toolshop.carts.read(filled.id)
    Verify.value(mixed.additional_discount_percentage, Check.CART_DISCOUNT).equals(
        RENTAL_PERCENTAGE
    )

    response = toolshop.api.cart.remove(filled.id, filled.entries[removed].product.id)

    Verify.response(response).has_status(204)
    left = toolshop.carts.read(filled.id)
    Verify.value(len(left.cart_items), Check.CART_LINES).equals(1)
    Verify.value(left.additional_discount_percentage, Check.CART_DISCOUNT).equals(None)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0109")
@pytest.mark.parametrize("basket", ORDER_BASKETS, ids=[basket.name for basket in ORDER_BASKETS])
def test_order_total_follows_the_discounts(
    toolshop: ToolshopManager, billing_address: Address, guest: Guest, basket: Basket
) -> None:
    """Every amount of an order follows from its products and discounts.

    Flow: fill a cart, order it as a guest, compare the invoice with our own calculation.
    """
    cart = toolshop.carts.fill(basket)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)

    response = toolshop.api.invoices.place_guest_order(order, guest)

    expected = OrderAmounts.of(basket, cart.subtotal())
    invoice = Verify.response(response).is_successful().fits(Invoice)
    Verify.value(invoice.subtotal, Check.SUBTOTAL).is_near(expected.subtotal, HALF_A_CENT)
    Verify.value(invoice.additional_discount_amount, Check.RENTAL_DISCOUNT).is_near(
        expected.rental_discount, HALF_A_CENT
    )
    Verify.value(invoice.eco_discount_amount, Check.ECO_DISCOUNT).is_near(
        expected.eco_discount, HALF_A_CENT
    )
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(expected.total, HALF_A_CENT)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts")
@pytest.mark.testcase("TC-0110")
def test_location_discount_applies_to_each_unit_price(toolshop: ToolshopManager) -> None:
    """The discount of a location lowers every price, and only in a cart with a location.

    Flow: fill a cart in Amsterdam and check each line, then the same products without a location.
    """
    # Without rounding, most prices would give the same answer and prove nothing about it.
    discount = toolshop.carts.location_discount(AMSTERDAM)
    filled = toolshop.carts.fill_rounded(LOCATED_RENTAL_WITH_ORDINARY, discount)
    prices = {entry.product.id: entry.product.price for entry in filled.entries}

    lines = toolshop.carts.read(filled.id).cart_items
    Verify.value(sorted(line.product_id for line in lines), Check.PRODUCT_IDS).equals(
        sorted(prices)
    )
    for line in lines:
        Verify.value(line.discount_percentage, Check.LINE_DISCOUNTS).equals(discount.percentage)
        Verify.value(line.discounted_price, Check.LOCATION_PRICES).equals(
            discount.price(prices[line.product_id])
        )

    # The same products in a cart without a location get no discount.
    plain = toolshop.carts.fill_with(*filled.entries)
    plain_lines = toolshop.carts.read(plain.id).cart_items
    Verify.value(
        [(line.discount_percentage, line.discounted_price) for line in plain_lines],
        Check.LINE_DISCOUNTS,
    ).equals([(None, None)] * len(filled.entries))


@pytest.mark.private_only
@pytest.mark.testcase("TC-0111")
def test_location_that_is_not_a_number_is_refused(toolshop: ToolshopManager) -> None:
    """A cart location that is not a number is refused as a mistake, and does not crash the API."""
    # A correct location works, so only the text can cause what follows.
    toolshop.carts.empty(AMSTERDAM)

    response = toolshop.api.cart.create(TEXT_LOCATION)

    # Accepting the text would be another defect than the known crash.
    Verify.value(response.status, Check.STATUS).differs_from(201)
    # Known bug: the API answers with a server error.
    with KnownDefect(Defect.CART_LOCATION):
        Verify.response(response).has_status(422)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0112")
@pytest.mark.parametrize("basket", LOCATED_BASKETS, ids=[basket.name for basket in LOCATED_BASKETS])
def test_order_total_with_a_location_discount(
    toolshop: ToolshopManager, billing_address: Address, guest: Guest, basket: Basket
) -> None:
    """Every amount of an order is right when the discount of a location applies as well.

    Flow: fill a cart in Amsterdam, order it as a guest, compare the invoice with our calculation.
    """
    discount = toolshop.carts.location_discount(AMSTERDAM)
    cart = toolshop.carts.fill_rounded(basket, discount)
    order = Order(cart_id=cart.id, address=billing_address, payment=CASH_ON_DELIVERY)

    response = toolshop.api.invoices.place_guest_order(order, guest)

    expected = OrderAmounts.of(basket, cart.subtotal(discount))
    invoice = Verify.response(response).is_successful().fits(Invoice)
    Verify.value(invoice.subtotal, Check.SUBTOTAL).is_near(expected.subtotal, HALF_A_CENT)
    Verify.value(invoice.additional_discount_amount, Check.RENTAL_DISCOUNT).is_near(
        expected.rental_discount, HALF_A_CENT
    )
    Verify.value(invoice.eco_discount_amount, Check.ECO_DISCOUNT).is_near(
        expected.eco_discount, HALF_A_CENT
    )
    Verify.value(invoice.total, Check.ORDER_TOTAL).is_near(expected.total, HALF_A_CENT)
