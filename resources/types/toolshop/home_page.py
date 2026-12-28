"""Made-up answers for the home page."""

from dataclasses import dataclass

from resources.types.toolshop.product_page import MockedSpecification
from utilities.types.json import Json

PAGE_SIZE = 9


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedProduct:
    """A product that exists only in a test."""

    name: str
    in_stock: bool = True
    price: float = 12.34
    is_eco_friendly: bool = False
    specifications: tuple[MockedSpecification, ...] = ()

    def as_json(self) -> Json:
        """Return the product as the API would describe it."""
        return {
            "id": self.name,
            "name": self.name,
            "description": "Exists only in this test.",
            "price": self.price,
            "is_location_offer": False,
            "is_rental": False,
            "co2_rating": "A",
            "in_stock": self.in_stock,
            "stock": int(self.in_stock),
            "is_eco_friendly": self.is_eco_friendly,
            "product_image": {"file_name": "pliers01.avif", "title": self.name},
            "category": {"id": "mocked", "name": "Hammer", "slug": "hammer"},
            "brand": {"id": "mocked", "name": "Moon Tools"},
            "specs": [specification.as_json() for specification in self.specifications],
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedSearch:
    """One page of products that exist only in a test. All pages before it are full."""

    products: tuple[MockedProduct, ...]
    page: int = 1
    last_page: int = 1

    @property
    def names(self) -> list[str]:
        """Product names, in the order they are returned."""
        return [product.name for product in self.products]

    def as_json(self) -> Json:
        """Return the results as one page of the API's answer."""
        before = PAGE_SIZE * (self.page - 1)
        return {
            "current_page": self.page,
            "last_page": self.last_page,
            "per_page": PAGE_SIZE,
            "from": before + 1,
            "to": before + len(self.products),
            "total": PAGE_SIZE * (self.last_page - 1) + len(self.products),
            "data": [product.as_json() for product in self.products],
        }
