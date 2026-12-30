"""Kinds of products that tests choose from, and the filters and sortings of the list."""

from dataclasses import dataclass, fields, replace
from decimal import Decimal
from enum import StrEnum
from typing import Self

from utilities.types.cells import TextList


class ProductKind(StrEnum):
    """A kind of product, as the cart's discount rules see it."""

    RENTAL = "rental"
    ECO_FRIENDLY = "eco-friendly"
    ORDINARY = "ordinary"

    @property
    def filters(self) -> dict[str, str]:
        """The query that lists products of this kind."""
        match self:
            case ProductKind.RENTAL:
                return {"is_rental": "true"}
            case ProductKind.ECO_FRIENDLY:
                return {"eco_friendly": "true"}
            case ProductKind.ORDINARY:
                return {}


class ProductSort(StrEnum):
    """Sortings of the product list, by the values that the API takes."""

    NAME_UP = "name,asc"
    NAME_DOWN = "name,desc"
    PRICE_UP = "price,asc"
    PRICE_DOWN = "price,desc"
    CO2_UP = "co2_rating,asc"
    CO2_DOWN = "co2_rating,desc"

    @property
    def field(self) -> str:
        """The field of a product that this sorts by."""
        return self.partition(",")[0]

    @property
    def is_descending(self) -> bool:
        """Whether the highest value comes first."""
        return self.endswith("desc")


class FilterKind(StrEnum):
    """A filter whose value a test takes from the products themselves."""

    NONE = "no filter"
    CATEGORIES = "two categories"
    BRAND = "one brand"
    PRICES = "price range"
    ECO_FRIENDLY = "eco-friendly"


@dataclass(frozen=True, slots=True, kw_only=True)
class PriceRange:
    """The lowest and highest price of a filter. Both belong to the range."""

    lowest: Decimal
    highest: Decimal

    def includes(self, price: Decimal) -> bool:
        """Return whether a price is in the range."""
        return self.lowest <= price <= self.highest


@dataclass(frozen=True, slots=True, kw_only=True)
class ProductFilter:
    """Filters of the product list, which apply together. The list leaves rentals out itself."""

    category_ids: tuple[str | int, ...] = ()
    brand_id: str | int | None = None
    prices: PriceRange | None = None
    eco_friendly: bool = False
    rentals: bool = False

    def as_query(self) -> dict[str, str]:
        """Return the filters as the API expects them, without the ones that are not set."""
        query: dict[str, str] = {}
        if self.category_ids:
            query["by_category"] = ",".join(str(category_id) for category_id in self.category_ids)
        if self.brand_id is not None:
            query["by_brand"] = str(self.brand_id)
        if self.prices is not None:
            query["between"] = f"price,{self.prices.lowest},{self.prices.highest}"
        # Never sent as false: staging reads any value as true.
        if self.eco_friendly:
            query["eco_friendly"] = "true"
        if self.rentals:
            query["is_rental"] = "true"
        return query

    def loosened(self) -> list[Self]:
        """Return one copy for every filter that is set, each without that filter."""
        unset = {item.name: getattr(type(self)(), item.name) for item in fields(self)}
        return [
            replace(self, **{name: value})
            for name, value in unset.items()
            if getattr(self, name) != value
        ]


NO_FILTER = ProductFilter()


@dataclass(frozen=True, slots=True, kw_only=True)
class FilterCombination:
    """Filters that apply together, by name, because IDs differ per environment."""

    name: str
    categories: TextList
    brand: str | None
    lowest: Decimal
    highest: Decimal
    eco_friendly: bool

    @property
    def prices(self) -> PriceRange:
        """The range that the prices must be in."""
        return PriceRange(lowest=self.lowest, highest=self.highest)


@dataclass(frozen=True, slots=True, kw_only=True)
class HostileText:
    """A search that returns products or a server error if the API runs it in a query."""

    name: str
    text: str
