"""Data that the products page of the Toolshop API returns."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A product. Its ID is text, except on staging, which runs an older version."""

    id: str | int
    name: str
    price: float


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductList:
    """One page of products."""

    current_page: int
    last_page: int
    total: int
    data: list[Product]
