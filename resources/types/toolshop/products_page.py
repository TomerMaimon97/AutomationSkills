"""Kinds of products that tests choose from."""

from enum import StrEnum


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
