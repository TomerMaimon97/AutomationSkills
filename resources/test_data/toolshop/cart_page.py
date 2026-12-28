"""Test data for carts."""

from decimal import Decimal

from resources.types.toolshop.cart_page import Basket, BasketLine, Location
from resources.types.toolshop.products_page import ProductKind

AMSTERDAM = Location(lat=52.37, lng=4.9)
TEXT_LOCATION = Location(lat="north", lng="east")
# Well formed, but no product has it.
UNKNOWN_PRODUCT_ID = "0" * 26
RENTAL_PERCENTAGE = Decimal(15)
# None leaves the quantity out. The API reads text such as "3" as a number.
INVALID_QUANTITIES = (None, "two", 1.5, 0, -1)

_RENTAL = BasketLine(kind=ProductKind.RENTAL)
_ECO_FRIENDLY = BasketLine(kind=ProductKind.ECO_FRIENDLY)
_TWO_ECO_FRIENDLY = BasketLine(kind=ProductKind.ECO_FRIENDLY, quantity=2)
_ORDINARY = BasketLine(kind=ProductKind.ORDINARY)
_TWO_ORDINARY = BasketLine(kind=ProductKind.ORDINARY, quantity=2)

RENTAL_WITH_ORDINARY = Basket(
    name="rental with an ordinary product",
    lines=(_RENTAL, _TWO_ORDINARY),
    has_rental_discount=True,
)
RENTALS_ONLY = Basket(name="two rentals", lines=(_RENTAL, _RENTAL))
ORDINARY_ONLY = Basket(name="two ordinary products", lines=(_ORDINARY, _ORDINARY))
TWO_ECO_FRIENDLY = Basket(
    name="two eco-friendly products",
    lines=(_ECO_FRIENDLY, _ECO_FRIENDLY),
    has_eco_discount=True,
)
LOCATED_RENTAL_WITH_ORDINARY = Basket(
    name="rental with an ordinary product and a location",
    lines=(_RENTAL, _TWO_ORDINARY),
    location=AMSTERDAM,
    has_rental_discount=True,
)

# TC-0112
LOCATED_BASKETS = (
    Basket(
        name="three of one product",
        lines=(BasketLine(kind=ProductKind.ORDINARY, quantity=3),),
        location=AMSTERDAM,
    ),
    LOCATED_RENTAL_WITH_ORDINARY,
)

# TC-0109
ORDER_BASKETS = (
    Basket(
        name="ordinary products",
        lines=(_TWO_ORDINARY, BasketLine(kind=ProductKind.ORDINARY, quantity=3)),
    ),
    RENTAL_WITH_ORDINARY,
    TWO_ECO_FRIENDLY,
    Basket(name="exactly half eco-friendly", lines=(_ECO_FRIENDLY, _ORDINARY)),
    Basket(
        name="just over half eco-friendly",
        lines=(_TWO_ECO_FRIENDLY, _ORDINARY),
        has_eco_discount=True,
    ),
    Basket(
        name="rental with eco-friendly products",
        lines=(_RENTAL, _TWO_ECO_FRIENDLY),
        has_rental_discount=True,
        has_eco_discount=True,
    ),
)
