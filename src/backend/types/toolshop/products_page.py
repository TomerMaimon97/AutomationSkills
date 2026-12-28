"""Data that the products page of the Toolshop API returns."""

from dataclasses import dataclass
from decimal import Decimal

from resources.types.toolshop.products_page import ProductKind


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A product. Its ID is text, except on staging, which runs an older version."""

    id: str | int
    name: str
    price: Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductList:
    """One page of products."""

    current_page: int
    last_page: int
    total: int
    data: list[Product]


@dataclass(frozen=True, slots=True, kw_only=True)
class CatalogProduct:
    """A product with the properties that decide its discounts."""

    id: str
    name: str
    price: Decimal
    is_rental: bool
    is_eco_friendly: bool
    in_stock: bool

    def suits(self, kind: ProductKind) -> bool:
        """Return whether a test can use this as a product of only this kind."""
        match kind:
            case ProductKind.RENTAL:
                # The shop marks every rental as out of stock, and still sells it.
                return self.is_rental and not self.is_eco_friendly
            case ProductKind.ECO_FRIENDLY:
                return self.is_eco_friendly and not self.is_rental and self.in_stock
            case ProductKind.ORDINARY:
                return not self.is_rental and not self.is_eco_friendly and self.in_stock


@dataclass(frozen=True, slots=True, kw_only=True)
class Catalog:
    """One page of products, with the properties that decide their discounts."""

    data: list[CatalogProduct]
