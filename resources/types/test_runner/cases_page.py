"""Test cases that tests make."""

from dataclasses import asdict, dataclass

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class NewCase:
    """A test case that is not stored yet."""

    title: str
    page: str
    site: str = "toolshop"
    level: str = "ui"
    description: str = ""

    def as_json(self) -> Json:
        """Return the fields as the API expects them."""
        return asdict(self)
