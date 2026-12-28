"""Products and responses for testing the verification methods."""

from dataclasses import dataclass

PRODUCTS_URL = "https://api.shop.example/products"
ERROR_BODY = '{"message": "Something broke"}'


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A minimal product."""

    name: str
    price: float


PLIERS = Product(name="Pliers", price=14.15)
HAMMER = Product(name="Hammer", price=12.58)
WRONG_PRICE = {"name": "Pliers", "price": "free"}
WRONG_FIELD = "price"
PRICE_LIMIT = 20
PRICES = (10, 34, 50)
PRICES_OVER_LIMIT = [34, 50]
PRICE_RULE = "price is at most 20"
NAME_CHECK = "product name"
PRICE_CHECK = "product price"
QUANTITY_CHECK = "quantity"
OTHER_ERROR = "real cause"
