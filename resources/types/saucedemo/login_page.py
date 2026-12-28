"""Users of SauceDemo."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class User:
    """Someone who signs in. The password never appears in output."""

    username: str
    password: str = field(repr=False)
