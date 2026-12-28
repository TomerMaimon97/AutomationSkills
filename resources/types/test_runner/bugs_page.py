"""Bugs that tests make."""

from dataclasses import asdict, dataclass

from utilities.types.json import Json


@dataclass(frozen=True, slots=True, kw_only=True)
class NewBug:
    """A bug that is not stored yet."""

    title: str
    page: str
    site: str = "toolshop"
    severity: str = "high"
    source: str = "database"
    test_cases: tuple[str, ...] = ()
    description: str = ""
    archived: bool = False

    def as_json(self) -> Json:
        """Return the fields as the API expects them."""
        return asdict(self)
