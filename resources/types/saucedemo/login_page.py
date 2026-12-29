"""Users of SauceDemo."""

from dataclasses import dataclass, field
from enum import StrEnum


@dataclass(frozen=True, slots=True, kw_only=True)
class User:
    """Someone who signs in. The password never appears in output."""

    username: str
    password: str = field(repr=False)


class PasswordKind(StrEnum):
    """Which password to enter. Tables name the kind, and never hold a password."""

    PUBLISHED = "published"
    RANDOM = "random"
    MISSING = "missing"


@dataclass(frozen=True, slots=True, kw_only=True)
class SignInRow:
    """A refused sign-in as its table describes it."""

    name: str
    username: str
    password: PasswordKind
    reason: str


@dataclass(frozen=True, slots=True, kw_only=True)
class RefusedSignIn:
    """Someone whom the shop must refuse, and the message that says why."""

    name: str
    user: User
    reason: str
