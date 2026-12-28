"""A stored item with its versions. Test cases and bugs are both records."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, Field, with_config


class RecordKind(StrEnum):
    """What a record is about."""

    CASE = "case"
    BUG = "bug"


class Author(StrEnum):
    """Who made a change. The site is public, so it never names a person."""

    OWNER = "owner"
    VISITOR = "visitor"
    CLAUDE = "claude"
    IMPORT = "import"


@dataclass(frozen=True, slots=True, kw_only=True)
class Record[Content]:
    """The current version of a record."""

    id: str
    content: Content
    linked_test: str | None
    version: int
    created_at: datetime
    created_by: Author
    updated_at: datetime
    updated_by: Author


@dataclass(frozen=True, slots=True, kw_only=True)
class RecordList[Content]:
    """One page of a list of records."""

    items: tuple[Record[Content], ...]
    total: int
    page: int
    page_size: int


@dataclass(frozen=True, slots=True, kw_only=True)
class Revision[Content]:
    """What a record held after one change."""

    version: int
    content: Content
    author: Author
    saved_at: datetime


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class RecordUpdate[Content]:
    """New content, and the version that it was based on."""

    version: Annotated[int, Field(ge=1, le=1_000_000)]
    content: Content


@dataclass(frozen=True, slots=True, kw_only=True)
class RecordSearch:
    """Which records to return."""

    match: dict[str, str | bool | list[str]]
    text: str = ""
    automated: bool | None = None
    page: int = 1


@dataclass(frozen=True, slots=True)
class JsonRow:
    """A row that the database returns as one JSON object."""

    data: object


@dataclass(frozen=True, slots=True)
class NumberRow:
    """A row that holds one number."""

    number: int


@dataclass(frozen=True, slots=True)
class IdRow:
    """A row that holds the ID of a record."""

    id: str
