"""Text that people may enter, with its limits."""

from typing import Annotated
from unicodedata import category

from pydantic import AfterValidator, StringConstraints

from resources.messages import ServerMessage


def _check_characters(value: str) -> str:
    """Refuse control characters. Postgres cannot store some, and none belong in text."""
    if any(category(character) == "Cc" and character not in "\n\r\t" for character in value):
        raise ValueError(ServerMessage.CONTROL_CHARACTERS)
    return value


# Also for types with limits of their own.
Clean = AfterValidator(_check_characters)

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200), Clean
]
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500), Clean]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000), Clean]
SearchText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100), Clean]
# Lower-case names, such as a page or a tag.
Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9-]{0,39}$")]
# Identifiers, such as HOME-01, TC-0001 or HOME-DEFECT-01.
Identifier = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9-]{0,39}$")]
