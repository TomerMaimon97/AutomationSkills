"""Data that the cart page of the Toolshop API returns."""

from dataclasses import dataclass
from decimal import Decimal

from resources.types.toolshop.cart_page import NO_LOCATION_DISCOUNT, LocationDiscount
from src.backend.types.toolshop.products_page import CatalogProduct, Product


@dataclass(frozen=True, slots=True, kw_only=True)
class NewCart:
    """The answer to creating a cart."""

    id: str


@dataclass(frozen=True, slots=True, kw_only=True)
class CartLine:
    """One product in a cart. The discount fields are for a cart with a location."""

    product_id: str
    quantity: int
    product: Product
    discount_percentage: Decimal | None
    discounted_price: Decimal | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class Cart:
    """A cart and its contents."""

    id: str
    additional_discount_percentage: Decimal | None
    cart_items: list[CartLine]

    @property
    def quantities(self) -> list[tuple[str, int]]:
        """The product ID and quantity of every line, sorted. A repeated line shows twice."""
        return sorted((line.product_id, line.quantity) for line in self.cart_items)


@dataclass(frozen=True, slots=True, kw_only=True)
class CartEntry:
    """A product that a test put in a cart."""

    product: CatalogProduct
    quantity: int


@dataclass(frozen=True, slots=True, kw_only=True)
class FilledCart:
    """A cart that a test filled, with what it should hold."""

    id: str
    entries: tuple[CartEntry, ...]

    @property
    def quantities(self) -> list[tuple[str, int]]:
        """The product ID and quantity of every entry, sorted as ``Cart.quantities``."""
        return sorted((entry.product.id, entry.quantity) for entry in self.entries)

    def subtotal(self, discount: LocationDiscount = NO_LOCATION_DISCOUNT) -> Decimal:
        """Work out the subtotal, with a location's discount on each unit price."""
        return sum(
            (discount.price(entry.product.price) * entry.quantity for entry in self.entries),
            Decimal(0),
        )
