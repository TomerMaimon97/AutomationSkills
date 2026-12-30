"""Made-up details and quantities for the product page."""

from dataclasses import dataclass

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class MockedSpecification:
    """A specification of a product that exists only in a test."""

    name: str
    value: str
    unit: str | None = None

    @property
    def units(self) -> list[str]:
        """The units that the page must show: one or none."""
        return [self.unit] if self.unit else []

    def as_json(self) -> Json:
        """Return the specification as the API would describe it."""
        return {
            "id": self.name,
            "spec_name": self.name,
            "spec_value": self.value,
            "spec_unit": self.unit,
        }


@dataclass(frozen=True, slots=True, kw_only=True)
class TypedQuantity:
    """A quantity that a shopper types, and what the page makes of it."""

    entered: str
    kept: int
    message: str | None = None

    @property
    def messages(self) -> list[str]:
        """The messages that the page must show: one or none."""
        return [self.message] if self.message else []
