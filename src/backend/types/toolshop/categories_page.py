"""Data that the categories page of the Toolshop API returns."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Subcategory:
    """A category that products belong to. Its ID is text, except on staging."""

    id: str | int
    name: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MainCategory:
    """A category of the menu, with its subcategories."""

    slug: str
    sub_categories: list[Subcategory]
