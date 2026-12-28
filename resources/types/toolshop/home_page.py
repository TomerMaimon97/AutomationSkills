"""Made-up answers for the home page."""

from dataclasses import dataclass

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedProduct:
    """A product that exists only in a test."""

    name: str
    in_stock: bool = True

    def as_json(self) -> Json:
        """Return the product as the API would describe it."""
        return {
            "id": self.name,
            "name": self.name,
            "description": "Exists only in this test.",
            "price": 12.34,
            "is_location_offer": False,
            "is_rental": False,
            "co2_rating": "A",
            "in_stock": self.in_stock,
            "stock": int(self.in_stock),
            "is_eco_friendly": False,
            "product_image": {"file_name": "pliers01.avif", "title": self.name},
            "category": {"id": "mocked", "name": "Hammer", "slug": "hammer"},
            "brand": {"id": "mocked", "name": "Moon Tools"},
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedSearch:
    """Search results that exist only in a test."""

    products: tuple[MockedProduct, ...]

    @property
    def names(self) -> list[str]:
        """Product names, in the order they are returned."""
        return [product.name for product in self.products]

    def as_json(self) -> Json:
        """Return the results as one page of the API's answer."""
        return {
            "current_page": 1,
            "last_page": 1,
            "per_page": 9,
            "from": 1,
            "to": len(self.products),
            "total": len(self.products),
            "data": [product.as_json() for product in self.products],
        }
