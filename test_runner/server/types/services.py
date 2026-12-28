"""What the server needs to answer requests."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass, field

from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.answer_writer import AnswerWriter


@dataclass(frozen=True, slots=True, kw_only=True)
class SiteSettings:
    """What the browser needs to know about this copy of the website."""

    has_assistant: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class Services:
    """The connections and settings of one server.

    Everyone can change test cases and bugs. Changes with the owner's token are not counted.
    """

    connect: Callable[[], AbstractContextManager[PostgresDatabase]] = field(repr=False)
    owner_token: str = field(default="", repr=False)
    # Lets a program add test runs, and nothing else. Without one, only the owner can.
    upload_token: str = field(default="", repr=False)
    # The header in which a trusted proxy puts the visitor's address.
    address_header: str = ""
    # The AI behind the assistant. Without one there is no assistant.
    writer: AnswerWriter | None = None
    # Makes the hashes of visitors' addresses impossible to guess back.
    visitor_key: str = field(default="", repr=False)
    # How many changes one visitor can make in a day.
    most_changes: int = 100


@dataclass(frozen=True, slots=True, kw_only=True)
class Health:
    """Whether the server and its database work."""

    healthy: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class LocalToken:
    """A token that works only on this computer."""

    token: str = field(repr=False)
