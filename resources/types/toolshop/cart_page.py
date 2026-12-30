"""Contents of carts, and the amounts that follow from them."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Self

from resources.types.toolshop.products_page import ProductKind
from utilities.types.cells import JsonValue, TextList
from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class Location:
    """Where a shopper is. Text is possible only to test that it is refused."""

    lat: float | str
    lng: float | str

    def as_json(self) -> Json:
        """Return the location as creating a cart expects it."""
        return {"lat": self.lat, "lng": self.lng}


@dataclass(frozen=True, slots=True, kw_only=True)
class BasketLine:
    """How many to buy of one product. Every line stands for another product."""

    kind: ProductKind
    quantity: int = 1


@dataclass(frozen=True, slots=True, kw_only=True)
class Basket:
    """What to put in a cart, and which discounts that must give."""

    name: str
    lines: tuple[BasketLine, ...]
    location: Location | None = None
    has_rental_discount: bool = False
    has_eco_discount: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class BasketRow:
    """A basket as its table describes it."""

    name: str
    # The kind and quantity of each line, such as ``rental:1``.
    lines: TextList
    is_located: bool
    has_rental_discount: bool
    has_eco_discount: bool
    testcases: TextList


@dataclass(frozen=True, slots=True, kw_only=True)
class InvalidQuantity:
    """A quantity that the API must refuse. ``None`` leaves it out."""

    name: str
    quantity: JsonValue


@dataclass(frozen=True, slots=True, kw_only=True)
class LocationDiscount:
    """The discount of a location, which applies to each unit price."""

    percentage: Decimal

    def price(self, unit_price: Decimal) -> Decimal:
        """Return the discounted unit price, rounded to cents."""
        return self._exact(unit_price).quantize(Decimal("0.01"), ROUND_HALF_UP)

    def line_amounts(self, unit_price: Decimal, quantity: int) -> list[Decimal]:
        """Return what a line of the cart shows: the price per piece, then of all pieces.

        With a discount, each is followed by its reduced one.
        """
        prices = [unit_price, self.price(unit_price)] if self.percentage else [unit_price]
        return [*prices, *(price * quantity for price in prices)]

    def shows_rounding(self, unit_price: Decimal, quantity: int) -> bool:
        """Return whether rounding each price gives another sum than rounding the sum."""
        exact_sum = self._exact(unit_price) * quantity
        rounded_sum = exact_sum.quantize(Decimal("0.01"), ROUND_HALF_UP)
        return self.price(unit_price) * quantity != rounded_sum

    def _exact(self, unit_price: Decimal) -> Decimal:
        return unit_price * (100 - self.percentage) / 100


NO_LOCATION_DISCOUNT = LocationDiscount(percentage=Decimal(0))


@dataclass(frozen=True, slots=True, kw_only=True)
class OrderAmounts:
    """The exact amounts of an order, worked out from the requirements."""

    subtotal: Decimal
    rental_discount: Decimal
    eco_discount: Decimal

    @property
    def total(self) -> Decimal:
        """What the shopper pays."""
        return self.subtotal - self.rental_discount - self.eco_discount

    @classmethod
    def of(cls, basket: Basket, subtotal: Decimal) -> Self:
        """Work out the discounts of a basket: 15% first, then 5% of what is left."""
        rental = subtotal * Decimal("0.15") if basket.has_rental_discount else Decimal(0)
        eco = (subtotal - rental) * Decimal("0.05") if basket.has_eco_discount else Decimal(0)
        return cls(subtotal=subtotal, rental_discount=rental, eco_discount=eco)
