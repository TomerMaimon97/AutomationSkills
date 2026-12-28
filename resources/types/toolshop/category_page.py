"""What a shopper can choose on a category page."""

from enum import StrEnum


class ListChoice(StrEnum):
    """A choice that must still apply on the next page of the list."""

    SORTING = "sorting"
    SUBCATEGORIES = "subcategories"
