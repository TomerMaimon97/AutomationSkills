"""Answers of the Test Runner API about test cases and bugs."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class StoredContent:
    """What test cases and bugs have in common."""

    title: str
    description: str
    archived: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class StoredRecord:
    """A stored test case or bug."""

    id: str
    version: int
    content: StoredContent


@dataclass(frozen=True, slots=True, kw_only=True)
class StoredList:
    """One page of a list."""

    items: tuple[StoredRecord, ...]
    total: int


@dataclass(frozen=True, slots=True, kw_only=True)
class OwnerToken:
    """Proof that the owner signed in."""

    token: str = field(repr=False)
