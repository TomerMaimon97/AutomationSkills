"""A product for testing the verification methods."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A minimal product."""

    name: str
    price: float
