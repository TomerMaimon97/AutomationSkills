"""Data that the favourites page of the Toolshop API returns."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Favorite:
    """A product that a customer marked as a favourite."""

    id: str
    user_id: str
    product_id: str
