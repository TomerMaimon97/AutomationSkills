"""What the server needs to answer requests."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass, field

from utilities.integrations.jwt_utils.jwt_verifier import JwtVerifier
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.answer_writer import AnswerWriter


@dataclass(frozen=True, slots=True, kw_only=True)
class SignIn:
    """What the browser needs to sign someone in. All of it is public."""

    url: str = ""
    key: str = ""
    is_local: bool = False
    has_assistant: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class Services:
    """The connections and settings of one server.

    Without a verifier or an owner, nobody can write.
    """

    connect: Callable[[], AbstractContextManager[PostgresDatabase]] = field(repr=False)
    verifier: JwtVerifier | None = None
    owner_id: str = ""
    # Lets a program add test runs, and nothing else. Without one, only the owner can.
    upload_token: str = field(default="", repr=False)
    sign_in: SignIn = field(default_factory=SignIn)
    # The header in which a trusted proxy puts the visitor's address.
    address_header: str = ""
    # The AI behind the assistant. Without one there is no assistant.
    writer: AnswerWriter | None = None
    # Makes the hashes of visitors' addresses impossible to guess back.
    visitor_key: str = field(default="", repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class Visitor:
    """What the person who sent a request may do."""

    can_edit: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class Health:
    """Whether the server and its database work."""

    healthy: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class LocalToken:
    """A token that works only on this computer."""

    token: str = field(repr=False)
