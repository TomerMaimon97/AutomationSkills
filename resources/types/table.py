"""A made-up row for testing tables."""

from dataclasses import dataclass

from utilities.types.cells import JsonValue, TextList


@dataclass(frozen=True, slots=True, kw_only=True)
class TableRow:
    """One field for each kind of cell."""

    name: str
    amount: int | None
    is_rental: bool = False
    tags: TextList = ()
    answer: JsonValue = None
