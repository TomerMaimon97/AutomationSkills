"""Data that the products page of the Toolshop API returns."""

from collections import Counter
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from decimal import Decimal

from resources.types.toolshop.products_page import ProductFilter, ProductKind, ProductSort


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


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductGroup:
    """The category or the brand of a product."""

    id: str | int
    name: str


@dataclass(frozen=True, slots=True, kw_only=True)
class RelatedProduct(Product):
    """A product that another product's page suggests."""

    category: ProductGroup


@dataclass(frozen=True, slots=True, kw_only=True)
class ListedProduct(RelatedProduct):
    """A product with everything that the list can be filtered or sorted by."""

    brand: ProductGroup
    co2_rating: str
    is_rental: bool
    is_eco_friendly: bool

    def matches(self, filters: ProductFilter) -> bool:
        """Return whether a list with these filters must show this product."""
        return (
            (not filters.category_ids or self.category.id in filters.category_ids)
            and (filters.brand_id is None or self.brand.id == filters.brand_id)
            and (filters.prices is None or filters.prices.includes(self.price))
            and (not filters.eco_friendly or self.is_eco_friendly)
            and self.is_rental == filters.rentals
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class ListedPage:
    """One page of the product list, with everything that it can be filtered or sorted by."""

    current_page: int
    last_page: int
    total: int
    data: list[ListedProduct]

    @property
    def names(self) -> list[str]:
        """Product names, in the order of the list."""
        return [product.name for product in self.data]


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductImage:
    """The picture of a product."""

    file_name: str


@dataclass(frozen=True, slots=True, kw_only=True)
class DetailedProduct(ListedProduct):
    """A product with what its own page and the rentals page show."""

    description: str
    product_image: ProductImage


@dataclass(frozen=True, slots=True, kw_only=True)
class RentalList:
    """The rentals, as the rentals page asks for them."""

    total: int
    data: list[DetailedProduct]


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductListing:
    """The products of all pages together, in the order of the list."""

    total: int
    products: list[ListedProduct]

    @property
    def labels(self) -> list[tuple[str, str]]:
        """The ID and name of every product, sorted. A repeated product shows twice."""
        return sorted((str(product.id), product.name) for product in self.products)

    @property
    def repeated(self) -> list[tuple[str, str]]:
        """The ID and name of every product that appears more than once."""
        return [label for label, count in Counter(self.labels).items() if count > 1]

    def values(self, sort: ProductSort) -> list[str | Decimal]:
        """Return what the list is sorted by, in its order. Upper and lower case count as equal."""
        values = (getattr(product, sort.field) for product in self.products)
        return [value.casefold() if isinstance(value, str) else value for value in values]

    def matching(self, filters: ProductFilter) -> "ProductListing":
        """Return the products that a list with these filters must show."""
        return self._of([product for product in self.products if product.matches(filters)])

    def in_categories(self, category_ids: AbstractSet[str | int]) -> "ProductListing":
        """Return the products of these categories."""
        return self._of(
            [product for product in self.products if product.category.id in category_ids]
        )

    @staticmethod
    def _of(products: list[ListedProduct]) -> "ProductListing":
        return ProductListing(total=len(products), products=products)
