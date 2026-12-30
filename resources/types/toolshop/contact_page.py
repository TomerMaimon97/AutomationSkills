"""Messages and files that tests send to the shop."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

from utilities.types.json import Json
from utilities.types.upload import Upload


class ContactField(StrEnum):
    """Fields of the form for a guest."""

    FIRST_NAME = "first name"
    LAST_NAME = "last name"
    EMAIL = "email"
    SUBJECT = "subject"
    TEXT = "message"


class MessageStatus(StrEnum):
    """How far the shop is with a message."""

    NEW = "NEW"
    RESOLVED = "RESOLVED"


@dataclass(frozen=True, slots=True, kw_only=True)
class ContactMessage:
    """A message to the shop."""

    subject: str
    text: str

    def as_json(self) -> dict[str, Json]:
        """Return the message as the API expects it from a signed-in customer."""
        return {"subject": self.subject, "message": self.text}

    def as_guest_json(self, name: str, email: str | None) -> dict[str, Json]:
        """Return the message as the API expects it from a guest. ``None`` leaves the email out."""
        sender: dict[str, Json] = {"name": name}
        return {**self.as_json(), **sender, **({} if email is None else {"email": email})}


@dataclass(frozen=True, slots=True, kw_only=True)
class RefusedFile:
    """A file that the shop or its API must refuse, and words with which it says why."""

    name: str
    file_name: str
    media_type: str
    content: bytes = b""
    reason: str

    @property
    def file(self) -> Upload:
        """The file to send."""
        return Upload(name=self.file_name, media_type=self.media_type, content=self.content)


@dataclass(frozen=True, slots=True, kw_only=True)
class IncorrectForm:
    """What a guest enters in the form, and every error that it must show."""

    name: str
    entered: Mapping[ContactField, str]
    errors: tuple[str, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class BadEmail:
    """An email address that the shop must refuse."""

    name: str
    email: str
