"""Products of SauceDemo, and the ways to sort them."""

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class SortOrder(StrEnum):
    """Choices of the sort list, by the values the shop gives them."""

    NAME_A_TO_Z = "az"
    NAME_Z_TO_A = "za"
    PRICE_LOW_TO_HIGH = "lohi"
    PRICE_HIGH_TO_LOW = "hilo"


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A product as the shop shows it."""

    name: str
    price_text: str

    @property
    def price(self) -> Decimal:
        """The price in dollars."""
        return Decimal(self.price_text.removeprefix("$"))

    @property
    def slug(self) -> str:
        """The name as the shop writes it in the test IDs of its buttons."""
        return self.name.lower().replace(" ", "-")
