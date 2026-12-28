"""Data that the messages page of the Toolshop API returns."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Message:
    """A customer's message. IDs are text, except on staging, which runs an older version."""

    id: str | int
    user_id: str | int
    subject: str
    message: str
    status: str


@dataclass(frozen=True, slots=True, kw_only=True)
class GuestMessage:
    """The answer to a message that a guest sent."""

    id: str | int
    name: str
    email: str
    subject: str
    message: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MessageList:
    """One page of a customer's messages."""

    data: list[Message]


@dataclass(frozen=True, slots=True, kw_only=True)
class Reply:
    """A reply to a message."""

    message: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MessageThread(Message):
    """A message and the replies to it."""

    replies: list[Reply]

    @property
    def reply_texts(self) -> list[str]:
        """The texts of the replies, sorted, because replies of the same second have no order."""
        return sorted(reply.message for reply in self.replies)


@dataclass(frozen=True, slots=True, kw_only=True)
class AttachmentRefusal:
    """The answer to a file that the API does not accept."""

    errors: list[str]
