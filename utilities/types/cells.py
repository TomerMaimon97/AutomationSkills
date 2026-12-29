"""Types of table cells that hold more than one plain value."""

from typing import Annotated

from pydantic import BeforeValidator
from pydantic import Json as JsonCell

from utilities.types.json import Json

CELL_SEPARATOR = ";"


def _split(cell: object) -> object:
    """Return the parts of a cell. Anything but text is left for Pydantic to judge."""
    return cell.split(CELL_SEPARATOR) if isinstance(cell, str) else cell


# Several texts in one cell, such as ``Hammer;Wrench``.
type TextList = Annotated[tuple[str, ...], BeforeValidator(_split)]
# A value written as JSON, so that ``5``, ``"5"``, ``false`` and ``null`` stay different.
type JsonValue = JsonCell[Json]
